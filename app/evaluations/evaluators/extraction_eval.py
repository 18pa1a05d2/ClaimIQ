#Field Accuracy

"""
actual_output = {
    "policy_number": "POL1001",
    "claim_amount": 25000.50,
    "incident_date": "2026-12-20"
}

expected_output = {
    "policy_number": "POL1001",
    "claim_amount": 25000.50,
    "incident_date": "2026-12-20"
}
"""
def field_accuracy(
    outputs: dict,
    reference_outputs: dict
):
    actual = outputs["extracted_data"]
    expected = reference_outputs["expected_results"]["document_extraction"]

    total_fields = len(expected)
    correct_fields = 0

    for field, expected_value in expected.items():

        actual_value = actual.get(field)

        if actual_value == expected_value:
            correct_fields += 1

    score = (
        correct_fields / total_fields
        if total_fields > 0 else 0
    )

    return {
        "field_accuracy": score
    }