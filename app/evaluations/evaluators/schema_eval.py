# schema evaluation

from app.schemas.claim import DocumentExtraction

def schema_eval(
    outputs: dict,
    reference_outputs: dict
):
    try:
        DocumentExtraction.model_validate(
            outputs["extracted_data"]
        )

        return {"schema_valid": 1}

    except Exception:
        return {"schema_valid": 0}