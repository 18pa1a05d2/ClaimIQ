
# output to expected output comparision
import json

from app.evaluations.evaluators.rag.judge import (
    correctness_judge
)


def correctness_evaluator(
    outputs: dict,
    reference_outputs: dict
):

    actual = outputs

    expected = reference_outputs

    result = correctness_judge.invoke({

        "expected": json.dumps(
            expected,
            indent=2
        ),

        "actual": json.dumps(
            actual,
            indent=2
        )
    })

    return {
        "key": "correctness",
        "score": result.score,
        "comment": result.reasoning
    }