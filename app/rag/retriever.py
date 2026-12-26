from pathlib import Path
from langchain_chroma import Chroma

from app.rag.embeddings import ClaimEmbeddings


BASE_DIR = Path(__file__).resolve().parents[2]

print(f"BASE directory is : {BASE_DIR}")

VECTOR_DB_PATH = BASE_DIR / "data" / "vector_store"


def get_retriever(policy_id: int):
    print("get retriever method")
    embedding_function = ClaimEmbeddings()

    vector_db = Chroma(
        collection_name="claimiq_policies",
        embedding_function=embedding_function,
        persist_directory=str(VECTOR_DB_PATH)
    )

    retriever = vector_db.as_retriever(
        search_type="similarity",
        search_kwargs={
            "k": 3,
            "filter": {
                "policy_id": policy_id
            }
        }
    )

    return retriever