from langsmith import evaluate
from dotenv import load_dotenv
load_dotenv()

from app.rag.rag_service import process_rag_query

from app.evaluations.evaluators.rag.evaluators.correctness_evaluator import (
    correctness_evaluator
)
from app.evaluations.evaluators.rag.evaluators.answer_relevance_evaluator import answer_relevance_evaluator
from app.evaluations.evaluators.rag.evaluators.retrieval_relevance_evaluator import retrieval_relevance_evaluator

def rag_target(inputs: dict):
    

    result = process_rag_query(
        claim_details=inputs["claim_details"],
        policy_details=inputs["policy_details"]
    )

    return {
        "eligibility_result": result["generated_response"],
    }


def run_evaluation():

    results = evaluate(
        rag_target,
        data="claimiq-rag-correctness",
        evaluators=[correctness_evaluator, answer_relevance_evaluator],
        experiment_prefix="claimiq-correctness"
    )

    print(results)


if __name__ == "__main__":
    run_evaluation()