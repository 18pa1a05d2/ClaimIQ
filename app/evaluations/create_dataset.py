from langsmith import Client

client = Client()

dataset_name = "ClaimIQ_PDF_Evaluation"

dataset = client.create_dataset(
    dataset_name=dataset_name,
    description="PDF-based document extraction evaluation"
)

inputs = [
    {"test_case_id": "claim_001"},
    {"test_case_id": "claim_002"}
]

outputs = [
    {
        "extracted_data": {
            "policy_number": "POL1001",
            "claim_amount": 25000.50,
            "incident_date": "2026-12-20"
        }
    },
    {
        "extracted_data": {
            "policy_number": "POL1002",
            "claim_amount": 40000.00,
            "incident_date": "2026-12-22"
        }
    }
]

client.create_examples(
    inputs=inputs,
    outputs=outputs,
    dataset_id=dataset.id
)

print("Dataset created successfully!")