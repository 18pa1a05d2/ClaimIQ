
# app/evaluations/evaluators/rag/datasets/correctness_dataset.py

from langsmith import Client
from dotenv import load_dotenv

load_dotenv()

client = Client()

DATASET_NAME = "claimiq-rag-correctness"


def create_correctness_dataset():

    # Create dataset if it does not exist
    if client.has_dataset(dataset_name=DATASET_NAME):
        dataset = client.read_dataset(
            dataset_name=DATASET_NAME
        )
    else:
        dataset = client.create_dataset(
            dataset_name=DATASET_NAME,
            description="Correctness evaluation for ClaimIQ RAG"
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
            },

            # Replace these expected values with the
            # manually verified ground truth for this case.
            "outputs": {
                "answer": {
                    "eligibility_result": {
                        "policy_number_match": True,
                        "policy_status": "ACTIVE",
                        "incident_date_check": "PASSED",
                        "coverage_check": "PASSED",
                        "exclusion_check": "NOT_VERIFIED",
                        "waiting_period_check": "NOT_VERIFIED",
                        "document_completeness": "NOT_VERIFIED",
                        "eligibility_status": "PENDING_REVIEW",
                        "reasons": [
                            "Policy is active",
                            "Further checks are required"
                        ],
                        "confidence_score": 0.90
                    },
                    "fraud_result": {
                        "document_consistency": "NOT_VERIFIED",
                        "duplicate_claim_check": "NOT_VERIFIED",
                        "amount_anomaly_check": "NOT_VERIFIED",
                        "date_consistency_check": "NOT_VERIFIED",
                        "information_mismatch_check": "NOT_VERIFIED",
                        "fraud_risk_level": "UNKNOWN",
                        "fraud_status": "INSUFFICIENT_INFORMATION",
                        "reasons": [
                            "Insufficient information for fraud assessment"
                        ],
                        "confidence_score": 0.50
                    }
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
    create_correctness_dataset()
