def check_fraud_risk(state):

    fraud_result = state["fraud_result"]

    if fraud_result["fraud_risk_level"] == "HIGH":
        return "human_review"

    return "claim_assessment"