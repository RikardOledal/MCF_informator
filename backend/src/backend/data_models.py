from dotenv import load_dotenv
from lancedb.embeddings import get_registry
from lancedb.pydantic import LanceModel, Vector
from pydantic import Field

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