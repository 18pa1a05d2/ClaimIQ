from app.rag.rag_service import process_rag_query


def evaluate_eligibility(claim_details, policy_details):

    eligibility_result = process_rag_query(claim_details, policy_details)

    return eligibility_result