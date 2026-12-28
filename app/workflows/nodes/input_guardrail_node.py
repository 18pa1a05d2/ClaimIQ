from app.guardrails.custom_guardrails.input_guardrail import validate_claim_input

def input_guardrail_node(state):
    print("executing input guardrail")

    result = validate_claim_input(state)

    if not result["is_valid"]:
        return {
            "guardrail_status": "FAILED",
            "guardrail_errors": result["errors"]
        }

    return {
        "guardrail_status": "PASSED",
        "guardrail_errors": []
    }