# compare input to retrieved docs
from pydantic import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate

from app.evaluations.evaluators.rag.judge import base_judge_llm


# 1. Define evaluation output schema

class RetrievalRelevanceJudgment(BaseModel):

    score: float = Field(
        description="Retrieval relevance score between 0 and 1",
        ge=0,
        le=1
    )

    is_relevant: bool = Field(
        description="Whether the retrieved documents are relevant to the input"
    )

    reason: str = Field(
        description="Explanation for the relevance score"
    )


# 2. Create evaluator prompt

retrieval_relevance_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are an expert evaluator for an insurance RAG system.

        Your task is to evaluate retrieval relevance.

        Compare the input claim and policy details against
        the retrieved documents.

        Evaluation criteria:

        1. Check whether retrieved documents are relevant to the input.
        2. Check whether they contain information useful for
           evaluating the insurance claim.
        3. Penalize irrelevant or unrelated documents.
        4. Consider whether important information required
           for the claim evaluation is missing.

        Scoring:
        1.0 - All retrieved documents are highly relevant.
        0.7 - Most retrieved documents are relevant.
        0.5 - Partially relevant documents.
        0.3 - Mostly irrelevant documents.
        0.0 - No relevant documents.

        Do not assume information that is not present
        in the retrieved documents.

        Return a structured evaluation.
        """
    ),
    (
        "human",
        """
        Input:

        {inputs}

        Retrieved Documents:

        {retrieved_documents}
        """
    )
])


# 3. Build structured LLM judge

retrieval_relevance_judge = (
    retrieval_relevance_prompt
    | base_judge_llm.with_structured_output(
        RetrievalRelevanceJudgment
    )
)


# 4. LangSmith evaluator

def retrieval_relevance_evaluator(
    outputs: dict,
    inputs: dict
):

    retrieved_documents = outputs.get(
        "retrieved_documents", []
    )

    judgment = retrieval_relevance_judge.invoke({
        "inputs": inputs,
        "retrieved_documents": retrieved_documents
    })

    print("INPUT:", inputs)
    print("RETRIEVED DOCUMENTS:", retrieved_documents)


    return {
        "key": "retrieval_relevance",
        "score": judgment.score,
        "comment": judgment.reason,
        "metadata": {
            "is_relevant": judgment.is_relevant
        }
    }
