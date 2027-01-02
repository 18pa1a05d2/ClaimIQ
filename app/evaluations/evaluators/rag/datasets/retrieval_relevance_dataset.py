from langsmith import Client
from dotenv import load_dotenv

from app.rag.retriever import get_retriever

load_dotenv()

client = Client()

DATASET_NAME = "claimiq-rag-groundedness"


def create_groundedness_dataset():

    if client.has_dataset(dataset_name=DATASET_NAME):
        dataset = client.read_dataset(
            dataset_name=DATASET_NAME
        )
    else:
        dataset = client.create_dataset(
            dataset_name=DATASET_NAME,
            description="Groundedness evaluation for ClaimIQ RAG"
        )

    policy_id = 1
    query = "Hospitalization expenses"

    # Retrieve actual documents from ChromaDB
    retriever = get_retriever(policy_id)

    docs = retriever.invoke(query)

    retrieved_documents = [
        {
            "source": doc.metadata.get("source"),
            "content": doc.page_content
        }
        for doc in docs
    ]

    examples = [
        {
            "inputs": {
                "retrieved_documents": retrieved_documents
            },
            "outputs": {}
        }
    ]

    client.create_examples(
        dataset_id=dataset.id,
        examples=examples
    )

    print(f"Dataset ready: {DATASET_NAME}")
    print(f"Retrieved {len(retrieved_documents)} documents")


if __name__ == "__main__":
    create_groundedness_dataset()