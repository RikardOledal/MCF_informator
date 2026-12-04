import re

from pydantic_ai import Agent

from backend.data_models import ChatTurn, RagResponse
from backend.models import nvidia_model
from backend.prompts import get_prompt
from backend.tools import retrieve_closest_skyddsrum, retrieve_mcf_documents

MAX_HISTORY_TURNS = 6
# Nemotron sometimes leaks raw tool-call tags into the answer text
TOOL_CALL_LEAK = re.compile(r"<tool_call>.*?(</tool_call>|$)", re.DOTALL)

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


@rag_agent.output_validator
def clean_answer(output: RagResponse) -> RagResponse:
    """Removes leaked tool-call tags from the answer before it reaches the user."""
    output.answer = TOOL_CALL_LEAK.sub("", output.answer).strip()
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
