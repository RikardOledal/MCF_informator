import logfire
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException

from backend.data_models import Prompt, RagResponse
from backend.observability import setup_logfire
from backend.rag import build_prompt, rag_agent

load_dotenv()
setup_logfire()

app = FastAPI(title="MCF Informator API")
logfire.instrument_fastapi(app)


@app.get("/health")
async def health() -> dict:
    """Simple check that the API is up."""
    return {"status": "ok"}


@app.post("/rag/query", response_model=RagResponse)
async def query_documentation(query: Prompt) -> RagResponse:
    """Sends the user's question to the agent and returns the answer with sources."""
    try:
        result = await rag_agent.run(build_prompt(query.prompt, query.history))
    except Exception as e:
        logfire.exception("Agent run failed")
        raise HTTPException(
            status_code=502, detail="The assistant could not answer right now."
        ) from e

    return result.output
