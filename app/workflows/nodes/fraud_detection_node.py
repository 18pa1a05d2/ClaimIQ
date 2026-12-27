from app.agents.fraud_detection_agent import detect_fraud
from app.workflows.nodes.helper import convert_to_dict

def fraud_detection_node(state):

    detect_fraud_input = {

        "claim_details": state["claim_details"],

        "extracted_documents":
            state["document_extraction_result"],

        "policy_details":
            state["policy_details"],
        
        "historical_claims": state["historical_claims"]
    }

    result = detect_fraud(detect_fraud_input)

    return {
        "fraud_detection_result": convert_to_dict(result)
    }