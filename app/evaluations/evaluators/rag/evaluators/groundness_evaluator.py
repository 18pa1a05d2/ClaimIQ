
from pydantic import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate

from app.evaluations.evaluators.rag.judge import base_judge_llm


# 1. Define evaluation output schema

class GroundednessJudgment(BaseModel):

    score: float = Field(
        description="Groundedness score between 0 and 1",
        ge=0,
        le=1
    )

    is_grounded: bool = Field(
        description="Whether the answer is supported by retrieved documents"
    )

    reason: str = Field(
        description="Explanation for the groundedness score"
    )


# 2. Create evaluation prompt

groundedness_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are an expert evaluator for an insurance RAG system.

        Your task is to evaluate the groundedness of a generated answer.

        Compare the retrieved documents against the generated answer.

        Evaluation criteria:

        1. Check whether the answer is supported by retrieved documents.
        2. Identify statements that are not supported by the documents.
        3. Identify fabricated or assumed information.
        4. Do not consider external knowledge.
        5. Evaluate every factual claim in the answer.

        Scoring:

        1.0 - All factual claims are supported by retrieved documents.
        0.7 - Most claims are supported, with minor unsupported details.
        0.5 - Some claims are supported and some are unsupported.
        0.3 - Most claims are unsupported.
        0.0 - The answer is entirely unsupported by retrieved documents.

        Do not penalize the answer for information it does not mention.

        Return a structured evaluation.
        """
    ),
    (
        "human",
        """
        Retrieved Documents:

        {retrieved_documents}

        Generated Answer:

        {answer}
        """
    )
])


# 3. Build structured LLM judge

groundedness_judge = (
    groundedness_prompt
    | base_judge_llm.with_structured_output(
        GroundednessJudgment
    )
)


# 4. LangSmith evaluator

def groundedness_evaluator(
    outputs: dict
):

    retrieved_documents = outputs.get(
        "retrieved_documents", []
    )

    answer = outputs.get(
        "generated_response",
        outputs.get("answer", "")
    )
    # Convert LangChain Documents into readable text
    if retrieved_documents and hasattr(retrieved_documents[0], "page_content"):
        retrieved_documents = "\n\n".join(
            doc.page_content for doc in retrieved_documents
        )

    elif isinstance(retrieved_documents, list):
        retrieved_documents = "\n\n".join(
            str(doc) for doc in retrieved_documents
        )
    print("RETRIEVED DOCUMENTS:", retrieved_documents)
    print("GENERATED ANSWER:", answer)
    judgment = groundedness_judge.invoke({
        "retrieved_documents": retrieved_documents,
        "answer": answer
    })

    return {
        "key": "groundedness",
        "score": judgment.score,
        "comment": judgment.reason,
        "metadata": {
            "is_grounded": judgment.is_grounded
        }
    }
