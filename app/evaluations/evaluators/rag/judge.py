
# judge.py

from pydantic import BaseModel, Field
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate


base_judge_llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0
)

class CorrectnessJudgment(BaseModel):

    score: float = Field(
        description="Correctness score between 0 and 1",
        ge=0,
        le=1
    )

    is_correct: bool = Field(
        description="Whether actual response is factually equivalent to expected response"
    )

    reasoning: str = Field(
        description="Explanation for the correctness score"
    )


correctness_llm = base_judge_llm.with_structured_output(
    CorrectnessJudgment, method="function_calling"
)


correctness_prompt = ChatPromptTemplate.from_messages([

    (
        "system",
        """
        You are an expert evaluator for an AI-based
        insurance claims intelligence platform.

        Compare the actual response with the expected response.

        Evaluate:

        1. Eligibility assessment correctness.
        2. Fraud assessment correctness.
        3. Correctness of individual checks.
        4. Correctness of final statuses.
        5. Factual consistency of reasons.

        Rules:

        - Do not penalize harmless wording differences.
        - Penalize incorrect decisions and unsupported claims.
        - Missing important fields should reduce the score.
        - Do not assume that similar confidence scores mean
          the answers are equivalent.

        Scoring:

        1.0 = Fully correct
        0.75 = Mostly correct
        0.50 = Partially correct
        0.25 = Mostly incorrect
        0.0 = Completely incorrect

        Return only the structured evaluation matching the provided schema.
        """
    ),

    (
        "human",
        """
        Expected Response:
        {expected}

        Actual Response:
        {actual}
        """
    )
])


correctness_judge = correctness_prompt | correctness_llm


# Answer Relevance Judge


class AnswerRelevanceJudgment(BaseModel):

    score: float = Field(
        description="Answer relevance score between 0 and 1",
        ge=0,
        le=1
    )

    reasoning: str = Field(
        description="Explanation of the relevance score"
    )

answer_relevance_llm = base_judge_llm.with_structured_output(
    AnswerRelevanceJudgment, method="function_calling"
)

answer_relevance_prompt = ChatPromptTemplate.from_messages([

    (
        "system",
        """
        You are an expert evaluator for an insurance
        claims intelligence platform.

        Evaluate whether the generated answer is relevant
        to the given claim and policy input.

        Consider:

        1. Does the answer address the provided claim?
        2. Does it address the provided policy?
        3. Are the eligibility checks relevant to the input?
        4. Does the answer avoid unrelated information?

        IMPORTANT:
        Evaluate relevance only.
        Do not evaluate factual correctness.

        Return only the structured evaluation matching the provided schema.
        - score: a number between 0 and 1
        - reasoning: explanation of your score

        Do not return any additional fields.
        """
    ),

    (
        "human",
        """
        Input:
        {input}

        Generated Answer:
        {answer}
        """
    )
])

answer_relevance_judge = answer_relevance_prompt | answer_relevance_llm



class RetrievalRelevanceJudgment(BaseModel):

    score: float = Field(
        description="Retrieval relevance score between 0 and 1",
        ge=0,
        le=1
    )

    reasoning: str = Field(
        description="Explanation of why the retrieved documents are relevant or irrelevant"
    )

retrieval_relevance_llm = base_judge_llm.with_structured_output(
    RetrievalRelevanceJudgment
)

retrieval_relevance_prompt = ChatPromptTemplate.from_messages([

    (
        "system",
        """
        You are an expert evaluator for an insurance
        claims intelligence platform.

        Evaluate the relevance of retrieved documents
        against the given claim and policy input.

        Consider:

        1. Does the retrieved document relate to the
           provided policy?
        2. Does it contain information relevant to
           the claim?
        3. Does it contain relevant coverage or exclusion
           information?
        4. Are the retrieved documents unrelated to
           the given input?

        IMPORTANT:
        - Evaluate retrieval relevance only.
        - Do not evaluate answer correctness.
        - Do not penalize documents simply because they
          contain additional information.
        - Penalize irrelevant or unrelated documents.

        Scoring:
        1.0 = All retrieved documents are highly relevant.
        0.75 = Most documents are relevant.
        0.50 = Partially relevant.
        0.25 = Mostly irrelevant.
        0.0 = Completely irrelevant.

        Return the result using the specified schema.
        """
    ),

    (
        "human",
        """
        Claim and Policy Input:
        {input}

        Retrieved Documents:
        {retrieved_docs}
        """
    )
])

retrieval_relevance_judge = (
    retrieval_relevance_prompt | retrieval_relevance_llm
)





