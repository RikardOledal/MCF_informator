from typing import Literal

from dotenv import load_dotenv
from lancedb.embeddings import get_registry
from lancedb.pydantic import LanceModel, Vector
from pydantic import BaseModel, Field

load_dotenv()

embedding_model = get_registry().get("cohere").create(name="embed-multilingual-v3.0")
EMBEDDING_DIM = 1024


class MCFArticle(LanceModel):
    doc_id: str
    title: str
    url: str
    filename: str = Field(description="Filename without .md ending")
    content: str = embedding_model.SourceField()
    embedding: Vector(EMBEDDING_DIM) = embedding_model.VectorField()


class ChatTurn(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class Prompt(BaseModel):
    prompt: str = Field(min_length=1, description="Question from the user")
    history: list[ChatTurn] = Field(
        default_factory=list, description="Earlier messages in the conversation, oldest first"
    )


class RagResponse(BaseModel):
    answer: str = Field(
        description="Answer to the user, in the same language as the user's question"
    )
    sources: list[str] = Field(
        default_factory=list,
        description="URLs of the MCF pages the answer is based on. "
        "Empty if no MCF documents were used.",
    )
