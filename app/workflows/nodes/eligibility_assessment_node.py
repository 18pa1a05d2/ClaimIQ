from app.agents.eligibility_agent import evaluate_eligibility
from app.workflows.nodes.helper import convert_to_dict

def eligibility_node(state):

    eligibility_input = {

        "claim_id": state["claim_details"]["claim_id"],

        "claim_number": state["claim_details"]["claim_number"],

        "claim_amount": state["claim_details"]["claim_amount"],

        "incident_date": state["claim_details"]["incident_date"],

        "description": state["claim_details"]["description"],

        "extracted_documents":
            state["document_extraction_result"],

        "policy_details":
            state["policy_details"]
    }

    result = evaluate_eligibility(
        eligibility_input,
        state["policy_details"]
    )

    return {
        "eligibility_result": convert_to_dict(result)
    }