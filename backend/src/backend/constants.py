from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
BACKEND_ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = PROJECT_ROOT / "data" / "MCF_markdown"
VECTOR_DATABASE_PATH = BACKEND_ROOT / "data" / "lancedb"
TABLE_NAME = "mcf_articles"
