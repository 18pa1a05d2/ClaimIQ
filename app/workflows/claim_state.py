from typing import TypedDict, Optional, Any


class ClaimState(TypedDict):

    # Input data
    claim_id: int
    claim_details: dict
    policy_details: dict
    extracted_documents: list
    historical_claims: list

    # Agent outputs
    document_extraction_result: Optional[dict]
    eligibility_result: Optional[dict]
    fraud_result: Optional[dict]
    claim_assessment_result: Optional[dict]
    eligibility_human_review: dict
    fraud_human_review: dict

    # Workflow management
    processing_status: str
    errors: list

    # guardrail information
    guardrail_status: str
    guardrail_errors: list[str]

    # Output Guardrail
    output_guardrail_status: str
    output_guardrail_errors: list[str]  