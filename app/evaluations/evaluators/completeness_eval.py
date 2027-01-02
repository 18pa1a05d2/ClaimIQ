
#completeness
def completeness_eval(
    outputs: dict,
    reference_outputs: dict
):
    actual = outputs["extracted_data"]
    expected = reference_outputs["expected_results"]["document_extraction"]

    required_fields = list(expected.keys())

    missing = [
        field for field in required_fields
        if actual.get(field) is None
        or actual.get(field) == ""
    ]

    score = (
        (len(required_fields) - len(missing))
        / len(required_fields)
        if required_fields else 1
    )

    return {
        "completeness": score,
        "missing_fields": missing
    }