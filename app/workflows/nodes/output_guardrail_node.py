from app.workflows.claim_state import ClaimState


def output_guardrail_node(state: ClaimState):

    print("Executing output guardrail node")

    assessment = state.get("claim_assessment_result")

    errors = []

    if not assessment:
        errors.append("Claim assessment result is missing")

    else:

        # 1. Validate assessment fields
        required_fields = [
            "claimed_amount",
            "eligible_expenses",
            "non_payable_expenses",
            "deductible_amount",
            "recommended_payable_amount",
            "coverage_check",
            "expense_validation",
            "assessment_status",
            "reasons"
        ]

        for field in required_fields:
            if field not in assessment:
                errors.append(f"Missing field: {field}")

        # 2. Validate financial amounts
        amount_fields = [
            "claimed_amount",
            "eligible_expenses",
            "non_payable_expenses",
            "deductible_amount",
            "recommended_payable_amount"
        ]

        for field in amount_fields:

            value = assessment.get(field)

            if not isinstance(value, (int, float)) or isinstance(value, bool):
                errors.append(f"Invalid numeric value: {field}")

            elif value < 0:
                errors.append(f"Negative amount detected: {field}")

        # 3. Validate payable amount
        eligible = assessment.get("eligible_expenses")
        payable = assessment.get("recommended_payable_amount")

        if (
            isinstance(eligible, (int, float))
            and not isinstance(eligible, bool)
            and isinstance(payable, (int, float))
            and not isinstance(payable, bool)
            and payable > eligible
        ):
            errors.append(
                "Recommended payable amount exceeds eligible expenses"
            )

        # 4. Validate assessment status
        valid_statuses = [
            "COMPLETED",
            "PENDING_REVIEW",
            "INSUFFICIENT_INFORMATION"
        ]

        if assessment.get("assessment_status") not in valid_statuses:
            errors.append("Invalid assessment status")

        # 5. Validate confidence score
        confidence = assessment.get("confidence_score")

        if confidence is not None:
            if (
                not isinstance(confidence, (int, float))
                or isinstance(confidence, bool)
                or not 0 <= confidence <= 1
            ):
                errors.append("Invalid confidence score")

    return {
        "output_guardrail_status": "FAILED" if errors else "PASSED",
        "output_guardrail_errors": errors
    }