#consistency

def consistency_eval(
    outputs: dict,
    reference_outputs: dict
):
    documents = outputs["documents"]

    policy_numbers = [
        doc["policy_number"]
        for doc in documents
        if doc.get("policy_number")
    ]

    consistent = (
        len(set(policy_numbers)) <= 1
    )

    return {
        "policy_consistency": int(consistent)
    }