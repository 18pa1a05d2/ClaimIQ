def convert_to_dict(result):

    if hasattr(result, "model_dump"):
        return result.model_dump(mode="json")

    return result