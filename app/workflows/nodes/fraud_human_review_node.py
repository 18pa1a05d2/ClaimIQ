from langgraph.types import interrupt


def fraud_human_review_node(state):

    fraud_result = state["fraud_detection_result"]

    review_request = {
        "review_type": "FRAUD",
        "claim_id": state["claim_id"],
        "ai_assessment": fraud_result,
        "message": "Please review the AI fraud risk assessment."
    }

    human_decision = interrupt(review_request)

    return {
        "fraud_human_review": human_decision
    }