
from langsmith import Client
from dotenv import load_dotenv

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

    examples = [
        {
            "inputs": {
                "policy_details": {
                    "policy_id": 1,
                    "policy_number": "POL1001",
                    "policy_type": "HEALTH",
                    "coverage_amount": 500000.0,
                    "start_date": "2026-01-01",
                    "end_date": "2026-12-31",
                    "status": "ACTIVE"
                },
                "claim_details": {
                    "claim_id": 1,
                    "claim_number": "CLM1001",
                    "claim_amount": 50000.0,
                    "incident_date": "2026-12-10",
                    "description": "Hospitalization expenses"
                }
            }
        }
    ]

    client.create_examples(
        dataset_id=dataset.id,
        examples=examples
    )

    print(f"Dataset ready: {DATASET_NAME}")


if __name__ == "__main__":
    create_groundedness_dataset()
