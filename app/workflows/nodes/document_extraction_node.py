from app.agents.document_agent import extract_claim_information
from app.workflows.nodes.helper import convert_to_dict


def document_extraction_node(state):
    print("executing document extraction node")

    result = extract_claim_information(
        state["extracted_documents"]
    )

    return {
        "document_extraction_result": convert_to_dict(result)
    }