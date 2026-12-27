from app.agents.claim_assessment_agent import assess_claim
from app.workflows.nodes.helper import convert_to_dict

def claim_assessment_node(state):

    assess_claim_input = {

        "claim_details": state["claim_details"],

        "extracted_documents":
            state["document_extraction_result"],

        "policy_details":
            state["policy_details"],
        
        "eligibility_result": state["eligibility_result"],

        "fraud_detection_result": state["fraud_detection_result"],
    }

    result = assess_claim(assess_claim_input)

    return {
        "claim_assessment_result": convert_to_dict(result)
    }