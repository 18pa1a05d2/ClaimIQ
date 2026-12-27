from langgraph.types import interrupt


def eligibility_human_review_node(state):

    eligibility_result = state["eligibility_result"]

    review_request = {
        "review_type": "ELIGIBILITY",
        "claim_id": state["claim_id"],
        "ai_assessment": eligibility_result,
        "message": "Please review the AI eligibility assessment."
    }

    # Pause workflow and wait for human input
    human_decision = interrupt(review_request)

    return {
        "eligibility_human_review": human_decision
    }