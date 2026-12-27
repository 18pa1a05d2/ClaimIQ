
from app.schemas.claim import FraudDetectionResult

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
import os
from dotenv import load_dotenv

load_dotenv()


llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0
)

structured_llm = llm.with_structured_output(
    FraudDetectionResult
)


def detect_fraud(fraud_input):

    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            """
            You are an Insurance Fraud Detection Agent.

            Your responsibility is to identify suspicious
            patterns, inconsistencies, and potential fraud
            indicators in insurance claims.

            Analyse the claim details, policy details,
            extracted documents, and historical claims.

            Perform the following checks:

            1. DOCUMENT CONSISTENCY:
            - Compare customer names, policy numbers,
              claim numbers, and other relevant details
              across documents.
            - Identify conflicting information.
            - Do not assume missing information is incorrect.

            2. DUPLICATE CLAIM DETECTION:
            - Compare the current claim with historical claims.
            - Identify duplicate or highly similar claims.
            - Consider claim amounts, incident dates,
              descriptions, and other available details.
            - Similarity alone does not prove fraud.

            3. AMOUNT ANOMALY:
            - Compare the claimed amount against hospital
              bills and supporting financial documents.
            - Identify differences or unusual amounts.
            - Do not classify a high amount as suspicious
              without supporting evidence.

            4. DATE CONSISTENCY:
            - Compare incident dates across claim details
              and supporting documents.
            - Identify conflicting dates.

            5. INFORMATION MISMATCH:
            - Compare claim information against extracted
              document information and policy details.
            - Identify mismatches and inconsistencies.

            DECISION GUIDELINES:

            - Use only the information provided.
            - Never invent missing information.
            - Return NOT_VERIFIED when information is insufficient.
            - Distinguish confirmed inconsistencies from
              potential fraud indicators.
            - Do not declare a claim fraudulent based only
              on a single mismatch.
            - Consider all available evidence before
              assigning the fraud risk level.

            CONFIDENCE SCORE:

            - Return a confidence score between 0 and 1.
            - It represents confidence in the overall
              fraud risk assessment.
            - It is not the probability that fraud occurred.
            - Reduce confidence when important information
              is unavailable.

            Return the result according to the
            provided FraudDetectionResult schema.
            """
        ),
        (
            "human",
            """
            Analyse the following insurance claim for
            potential fraud indicators.

            CLAIM DETAILS:
            {claim_details}

            POLICY DETAILS:
            {policy_details}

            EXTRACTED DOCUMENTS:
            {extracted_documents}

            HISTORICAL CLAIMS:
            {historical_claims}

            Evaluate all fraud detection checks and
            provide reasons for your assessment.
            """
        )
    ])

    chain = prompt | structured_llm

    response = chain.invoke({
        "claim_details": str(fraud_input["claim_details"]),
        "policy_details": str(fraud_input["policy_details"]),
        "extracted_documents": str(fraud_input["extracted_documents"]),
        "historical_claims": str(fraud_input["historical_claims"])
    })
    print(f"response : {response}")

    return response
