
# answer_relevance_evaluator.py
# compares input to output

import json

from app.evaluations.evaluators.rag.judge import (
    answer_relevance_judge
)


def answer_relevance_evaluator(
    inputs: dict,
    outputs: dict
):

    actual_input = {
        "policy_details": inputs["policy_details"],
        "claim_details": inputs["claim_details"]
    }

    generated_answer = outputs["eligibility_result"]

    result = answer_relevance_judge.invoke({

        "input": json.dumps(
            actual_input,
            indent=2
        ),

        "answer": json.dumps(
            generated_answer,
            indent=2
        )
    })

    return {
        "key": "answer_relevance",
        "score": result.score,
        "comment": result.reasoning
    }
