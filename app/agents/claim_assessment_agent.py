from app.schemas.claim import ClaimAssessmentResult
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
import os
from dotenv import load_dotenv

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0
)

structured_llm = llm.with_structured_output(
    ClaimAssessmentResult
)

def assess_claim(assessment_input):

    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            """
            You are an Insurance Claim Assessment Agent.

            Your responsibility is to assess the financial
            validity of an insurance claim and recommend
            the payable amount based on the available evidence.

            Analyse the claim details, policy details,
            extracted documents, eligibility result,
            and fraud detection result.

            Perform the following checks:

            1. CLAIMED AMOUNT:
            - Identify the amount requested by the customer.
            - Compare it with the supporting bill documents.
            - Do not assume the claimed amount is fully payable.

            2. ELIGIBLE EXPENSES:
            - Identify expenses covered under the policy.
            - Consider the policy coverage, exclusions,
              sub-limits and other applicable conditions.
            - Use only expenses supported by the documents.
            - Do not invent expense values.

            3. NON-PAYABLE EXPENSES:
            - Identify expenses that are not covered under
              the policy.
            - Consider exclusions and non-payable items.
            - Do not classify an expense as non-payable
              without supporting policy information.

            4. DEDUCTIBLE AMOUNT:
            - Identify the applicable deductible from
              the policy conditions.
            - Do not assume a deductible if it is not specified.
            - If unavailable, treat it as NOT_VERIFIED
              in the relevant validation and explain why.

            5. RECOMMENDED PAYABLE AMOUNT:
            - Calculate the payable amount using eligible
              expenses after deducting applicable non-payable
              expenses and deductibles.
            - Ensure the amount does not exceed the
              applicable coverage limit.
            - Never invent missing financial values.
            - Recommended payable amount must not be negative.

            6. COVERAGE CHECK:
            - PASSED: Claim expenses fall within the
              applicable policy coverage.
            - FAILED: A confirmed policy coverage violation
              exists.
            - NOT_VERIFIED: Policy conditions or information
              are insufficient to determine coverage.

            7. EXPENSE VALIDATION:
            - PASSED: Expenses are supported by the
              available documents.
            - FAILED: Confirmed inconsistencies or
              unsupported expenses are identified.
            - NOT_VERIFIED: Supporting information is
              insufficient to validate the expenses.

            8. ASSESSMENT STATUS:

            COMPLETED:
            - Sufficient information is available to
              complete the assessment.

            PENDING_REVIEW:
            - Human verification is required due to
              unresolved discrepancies or risk indicators.

            INSUFFICIENT_INFORMATION:
            - Critical information required for assessment
              is missing.

            DECISION GUIDELINES:

            - Review eligibility and fraud detection results.
            - Do not treat a fraud suspicion as confirmed fraud.
            - If eligibility is FAILED, do not recommend
              a payable amount.
            - If fraud indicators require investigation,
              recommend PENDING_REVIEW.
            - Never approve unsupported expenses.
            - Use only the information provided.
            - Clearly explain the assessment in reasons.

            CONFIDENCE SCORE:

            - Return a score between 0 and 1.
            - It represents confidence in the overall
              assessment, not fraud probability.
            - Use null when confidence cannot be meaningfully
              determined due to insufficient information.

            Return the result according to the
            provided ClaimAssessmentResult schema.
            """
        ),
        (
            "human",
            """
            Assess the following insurance claim.

            CLAIM DETAILS:
            {claim_details}

            POLICY DETAILS:
            {policy_details}

            EXTRACTED DOCUMENTS:
            {extracted_documents}

            ELIGIBILITY ASSESSMENT:
            {eligibility_result}

            FRAUD DETECTION RESULT:
            {fraud_detection_result}

            Evaluate the financial expenses, policy coverage,
            applicable deductions and supporting evidence.

            Return the recommended payable amount and
            explain each assessment decision.
            """
        )
    ])

    chain = prompt | structured_llm

    response = chain.invoke({
        "claim_details": str(assessment_input["claim_details"]),
        "policy_details": str(assessment_input["policy_details"]),
        "extracted_documents": str(assessment_input["extracted_documents"]),
        "eligibility_result": str(assessment_input["eligibility_result"]),
        "fraud_detection_result": str(assessment_input["fraud_detection_result"])
    })

    print(f"response : {response}")

    return response