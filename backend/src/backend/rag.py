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
# e.g. "Källa: https://www.mcf.se/..." or a list of MCF links. The OpenStreetMap map link is kept.
SOURCE_URL = r"<?https?://\S*(mcf\.se|msb\.se)\S*?>?"
SOURCE_HEADING = re.compile(
    r"^[ \t]*\**(källa|källor|source|sources|المصدر|المصادر)\**[ \t]*:[ \t]*\**[ \t]*"
    rf"({SOURCE_URL})?[ \t]*$",
    re.IGNORECASE | re.MULTILINE,
)
SOURCE_LINE = re.compile(rf"^[ \t]*[-*•]?[ \t]*{SOURCE_URL}[ \t]*$", re.MULTILINE)
EXTRA_BLANK_LINES = re.compile(r"\n{3,}")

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


def remove_sources_from_answer(answer: str) -> str:
    """Removes source headings and lines with MCF links from the answer text."""
    answer = SOURCE_HEADING.sub("", answer)
    answer = SOURCE_LINE.sub("", answer)
    return EXTRA_BLANK_LINES.sub("\n\n", answer)


@rag_agent.output_validator
def clean_answer(output: RagResponse) -> RagResponse:
    """Removes leaked tool-call tags and sources from the answer before it reaches the user."""
    answer = TOOL_CALL_LEAK.sub("", output.answer)
    output.answer = remove_sources_from_answer(answer).strip()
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
