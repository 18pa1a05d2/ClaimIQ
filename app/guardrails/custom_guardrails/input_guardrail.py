
from datetime import date


def validate_claim_input(state):
    print("executing inputguararail")

    claim_details = state.get("claim_details", {})

    claim_amount = claim_details["claim_amount"]
    incident_date = claim_details["incident_date"]

    print(f"claim amount : {claim_amount} and incident_date : {incident_date}")

    errors = []

    # 1. Validate claim amount
    if claim_amount is None or claim_amount <= 0:
        errors.append(
            "Claim amount must be greater than zero"
        )

    # 2. Validate incident date
    if not incident_date:
        errors.append("Incident date is required")

    else:
        # Convert string to date
        if isinstance(incident_date, str):
            incident_date = date.fromisoformat(incident_date)

        if incident_date > date.today():
            errors.append(
                "Incident date cannot be in the future"
            )

    return {
        "is_valid": len(errors) == 0,
        "errors": errors
    }
