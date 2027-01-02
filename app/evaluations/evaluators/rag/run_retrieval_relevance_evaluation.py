
from langsmith import evaluate
from dotenv import load_dotenv
from app.rag.retriever import get_retriever

load_dotenv()

from app.rag.rag_service import process_rag_query

from app.evaluations.evaluators.rag.evaluators.retrieval_relevance_evaluator import (
    retrieval_relevance_evaluator
)


def rag_target(inputs: dict):
    
    policy_details = inputs["policy_details"]
    claim_details = inputs["claim_details"]

     # Get retriever for the policy
    retriever = get_retriever(
        policy_id=policy_details["policy_id"]
    )

    # Construct retrieval query
    query = claim_details["description"]
    retrieved_docs = retriever.invoke(query)
    return {
        "retrieved_documents": [
            {
                "content": doc.page_content,
                "metadata": doc.metadata
            }
            for doc in retrieved_docs
        ]
    }




def run_evaluation():

    results = evaluate(
        rag_target,
        data="claimiq-rag-retrieval-relevance",
        evaluators=[
            retrieval_relevance_evaluator
        ],
        experiment_prefix="claimiq-retrieval-relevance"
    )

    print(results)


if __name__ == "__main__":
    run_evaluation()
