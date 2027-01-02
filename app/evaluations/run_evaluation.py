import json
from pathlib import Path

# Import your existing functions
from app.services.document_processing.document_service import extract_document_text
from app.agents.document_agent import extract_claim_information

from app.evaluations.evaluators.completeness_eval import completeness_eval
from app.evaluations.evaluators.cross_document_consistency_eval import consistency_eval
from app.evaluations.evaluators.extraction_eval import field_accuracy
from app.evaluations.evaluators.schema_eval import schema_eval

BASE_DIR = Path(__file__).resolve().parent
TEST_CASES_DIR = BASE_DIR /"test_cases"


def run_test_case(test_case_id):

    print(f"\nEvaluating: {test_case_id}")

    # 1. Locate test case
    claim_folder = TEST_CASES_DIR / test_case_id

    # 2. Load test metadata
    with open(claim_folder / "claim.json") as file:
        test_case = json.load(file)

    # 3. Load expected output
    with open(claim_folder / "expected_output.json") as file:
        reference_outputs = json.load(file)

    # 4. Extract text from each PDF
    extracted_documents = {}

    for doc_type, filename in test_case["documents"].items():

        pdf_path = claim_folder / filename

        text = extract_document_text(str(pdf_path))

        extracted_documents[doc_type] = text

    # 5. INVOKE YOUR DOCUMENT EXTRACTION AGENT
    actual_result = extract_claim_information(
        extracted_documents
    )

    actual_data = actual_result.model_dump()

    print("\nActual Extraction:")
    print(actual_data)

    # 6. Prepare evaluator inputs
    outputs = {
        "extracted_data": actual_data,
        "documents": [
            {"policy_number": actual_data.get("policy_number")}
        ]
    }

    # Adjust this based on your expected_output.json structure
    reference = reference_outputs

    # 7. Run four evaluators
    results = {}

    results.update(completeness_eval(outputs, reference))
    results.update(consistency_eval(outputs, reference))
    results.update(field_accuracy(outputs, reference))
    results.update(schema_eval(outputs, reference))

    print("\nEvaluation Results:")
    print(results)

    return results


if __name__ == "__main__":

    for test_case_id in ["claim_001", "claim_002"]:
        run_test_case(test_case_id)