from pathlib import Path
from langchain_chroma import Chroma

from app.rag.embeddings import ClaimEmbeddings


BASE_DIR = Path(__file__).resolve().parents[2]

VECTOR_DB_PATH = BASE_DIR / "app" / "data" / "vector_store"


def create_vector_store(chunks):
    print("create_vector_store")
    embedding_function = ClaimEmbeddings()

    vector_db = Chroma.from_documents(
        documents=chunks,
        embedding=embedding_function,
        collection_name="claimiq_policies",
        persist_directory=str(VECTOR_DB_PATH)
    )

    return vector_db