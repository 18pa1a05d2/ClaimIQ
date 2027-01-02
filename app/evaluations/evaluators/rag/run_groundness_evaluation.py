from langsmith import evaluate
from dotenv import load_dotenv

load_dotenv()

from app.rag.rag_service import process_rag_query

from app.evaluations.evaluators.rag.evaluators.groundness_evaluator import (
    groundedness_evaluator
)


def rag_target(inputs: dict):

    result = process_rag_query(
        claim_details=inputs["claim_details"],
        policy_details=inputs["policy_details"]
    )

    return {
        "retrieved_documents": result["retrieved_documents"],
        "generated_response": result["generated_response"]
    }


def run_evaluation():

    results = evaluate(
        rag_target,
        data="claimiq-rag-groundedness",
        evaluators=[
            groundedness_evaluator
        ],
        experiment_prefix="claimiq-groundedness"
    )

    print(results)


if __name__ == "__main__":
    run_evaluation()