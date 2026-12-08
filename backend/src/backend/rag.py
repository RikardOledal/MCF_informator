import re

from pydantic_ai import Agent

from backend.data_models import ChatTurn, RagResponse
from backend.models import nvidia_model
from backend.prompts import get_prompt
from backend.tools import retrieve_closest_skyddsrum, retrieve_mcf_documents

MAX_HISTORY_TURNS = 6
# Nemotron sometimes leaks raw tool-call tags into the answer text
TOOL_CALL_LEAK = re.compile(r"<tool_call>.*?(</tool_call>|$)", re.DOTALL)

# Sources belong in `sources`, not in the answer text. The model sometimes writes them anyway,
# e.g. "Källa: https://www.mcf.se/...", a list of MCF links or a <sources> block.
# Links to the shelter map (msb.se) and OpenStreetMap are allowed in the answer and kept.
SOURCE_URL = r"<?https?://\S*mcf\.se\S*?>?"
SOURCE_HEADING_LINE = re.compile(
    r"^[ \t]*\**(källa|källor|sidor som användes|source|sources|المصدر|المصادر)\**[ \t]*:.*$",
    re.IGNORECASE | re.MULTILINE,
)
SOURCE_LINE = re.compile(rf"^[ \t]*[-*•]?[ \t]*{SOURCE_URL}[ \t]*$", re.MULTILINE)
SOURCES_BLOCK = re.compile(r"<sources>(.*?)(</sources>|$)", re.DOTALL | re.IGNORECASE)
URL = re.compile(r"https?://[^\s\"'\]<>,]+")
EXTRA_BLANK_LINES = re.compile(r"\n{3,}")
# a short last line ending with ":" is left over when the links under it were removed
DANGLING_LAST_LINE = re.compile(r"\n[^\n]{0,60}:[ \t]*$")

rag_agent = Agent(
    model=nvidia_model(),
    retries=2,
    output_type=RagResponse,
    tools=[retrieve_mcf_documents, retrieve_closest_skyddsrum],
)


@rag_agent.instructions
def load_instructions() -> str:
    """Fetches the agent instructions from Logfire on every run."""
    return get_prompt("mcf_agent_instructions")


def move_sources_to_list(output: RagResponse) -> None:
    """
    Moves MCF links and URLs in a leaked <sources> block from the answer into `sources`,
    so no source is lost when the answer text is cleaned.
    """
    block_urls = [
        url for block in SOURCES_BLOCK.findall(output.answer) for url in URL.findall(block[0])
    ]
    mcf_urls = [url for url in URL.findall(output.answer) if "mcf.se" in url]
    for url in block_urls + mcf_urls:
        if url not in output.sources:
            output.sources.append(url)
    output.answer = SOURCES_BLOCK.sub("", output.answer)


def remove_sources_from_answer(answer: str) -> str:
    """Removes source lines ("Källa: ...") and lines with only an MCF link from the answer."""
    answer = SOURCE_HEADING_LINE.sub("", answer)
    answer = SOURCE_LINE.sub("", answer)
    answer = DANGLING_LAST_LINE.sub("", answer.rstrip())
    return EXTRA_BLANK_LINES.sub("\n\n", answer)


@rag_agent.output_validator
def clean_answer(output: RagResponse) -> RagResponse:
    """Removes leaked tool-call tags and sources from the answer before it reaches the user."""
    output.answer = TOOL_CALL_LEAK.sub("", output.answer)
    move_sources_to_list(output)
    output.answer = remove_sources_from_answer(output.answer).strip()
    return output


def build_prompt(question: str, history: list[ChatTurn]) -> str:
    """
    Adds the latest turns of the conversation to the question,
    so follow-ups like an address after 'which address?' keep their context.
    """
    if not history:
        return question

    recent = history[-MAX_HISTORY_TURNS:]
    conversation = "\n".join(f"{turn.role}: {turn.content}" for turn in recent)
    return f"Earlier conversation:\n{conversation}\n\nNew message from the user: {question}"


if __name__ == "__main__":
    from dotenv import load_dotenv

    from backend.observability import setup_logfire

    load_dotenv()
    setup_logfire()

    test_questions = [
        "Hur mycket vatten behöver jag ha hemma?",
        "Var är närmaste skyddsrum till Drottninggatan 1, Stockholm?",
        "Var är närmaste skyddsrum till Sveavägen 44, Stockholm?",
    ]
    for question in test_questions:
        result = rag_agent.run_sync(question)
        print(f"\nQ: {question}\nA: {result.output.answer}\nSources: {result.output.sources}")
