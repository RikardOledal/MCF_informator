import textwrap
import time
from pathlib import Path

import lancedb

from backend.constants import DATA_PATH, TABLE_NAME, VECTOR_DATABASE_PATH
from backend.data_models import MCFArticle


def parse_markdown(filepath: Path) -> tuple[str, str, str]:
    """Reads a .md-file and extracts title, url and body as a tuple (title, url, body)"""
    text = filepath.read_text(encoding="utf-8")

    # Failsafe if file is missing ---
    title = filepath.stem
    url = ""
    body = text.strip()

    # Extract title, url and body from document
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) == 3:
            frontmatter, body = parts[1], parts[2].strip()
            for line in frontmatter.splitlines():
                if line.startswith("title:"):
                    title = line.removeprefix("title:").strip()
                elif line.startswith("url:"):
                    url = line.removeprefix("url:").strip()

    return title, url, body


def chunk_text(text: str, max_chars: int = 1200) -> list[str]:
    """Chunk up the texts into parts that are not bigger than max number of characters.
    Returns a list of strings."""
    # Splits document into list where 2 line breaks appears
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks: list[str] = []
    current_chunk = ""

    # Chunks paragraphs into parts not bigger than max_chars
    for paragraph in paragraphs:
        if len(current_chunk) + len(paragraph) + 2 <= max_chars:
            current_chunk = f"{current_chunk}\n\n{paragraph}".strip()
        else:
            if current_chunk:
                chunks.append(current_chunk)
            # If a paragraph is bigger than max_chars make it into smaller parts
            if len(paragraph) > max_chars:
                chunks.extend(textwrap.wrap(paragraph, width=max_chars, break_long_words=False))
                current_chunk = ""
            else:
                current_chunk = paragraph

    if current_chunk:
        chunks.append(current_chunk)

    return chunks


def ingest_docs_to_vector_db(
    input_path: Path | str = DATA_PATH,
    db_path: Path | str = VECTOR_DATABASE_PATH,
    batch_size: int = 50,
) -> None:
    """
    Creates or overwrite table in LanceDB.
    Creates chunks to load into Database.
    Ingests one batch at the time.
    """
    input_path = Path(input_path)
    db_path = Path(db_path)
    db_path.mkdir(parents=True, exist_ok=True)
    vector_db = lancedb.connect(uri=db_path)

    table = vector_db.create_table(TABLE_NAME, schema=MCFArticle, mode="overwrite")

    records: list[dict] = []
    md_files = sorted(input_path.glob("*.md"))

    # Extracts title, url and a chunked body
    for filepath in md_files:
        title, url, body = parse_markdown(filepath)
        chunks = chunk_text(body)

        # Create dict to put in records-list
        for idx, chunk in enumerate(chunks):
            records.append(
                {
                    "doc_id": f"{filepath.stem}_{idx}",
                    "title": title,
                    "url": url,
                    "filename": filepath.stem,
                    "content": f"{title}\n\n{chunk}",
                }
            )

    print(f"Loads {len(records)} chunks from {len(md_files)} files to LanceDB...")

    # Ingests one batch at the time.
    for i in range(0, len(records), batch_size):
        batch = records[i : i + batch_size]
        table.add(batch)
        print(f"  Ingested: {min(i + batch_size, len(records))}/{len(records)}")
        if i + batch_size < len(records):
            time.sleep(10)

    print(f"Done! Database is saved in {db_path}")


if __name__ == "__main__":
    ingest_docs_to_vector_db()
