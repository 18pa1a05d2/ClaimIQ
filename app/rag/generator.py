
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from app.schemas.claim import EligibilityResult
from dotenv import load_dotenv
load_dotenv()


llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0
)


def generate_response(claim_details, policy_details, retrieved_docs):

    # 1. Combine retrieved policy chunks into context
    print("Incorporating RAG results")

    context = "\n\n".join(
        doc.page_content for doc in retrieved_docs
    )

    # 2. Define prompt
    prompt = ChatPromptTemplate.from_template("""
    You are an insurance eligibility analysis assistant.

    Analyze the insurance claim using ONLY the information
    provided below.

    Claim Details:
    {claim_details}

    Customer Policy Details:
    {policy_details}

    Retrieved Policy Information:
    {context}

    Instructions:

    1. Check whether the policy number in the claim documents
       matches the customer policy number.

    2. Check whether the policy was active on the incident date.

    3. Check whether the claim amount is within the coverage amount.

    4. Check relevant exclusions and waiting periods using
       the retrieved policy information.

    5. Identify missing documents or information.

    6. Identify contradictions between claim details,
       customer policy details, and retrieved policy information.

    7. If information is unavailable, use NOT_VERIFIED.
       Do not assume that a missing policy clause means
       there are no exclusions or waiting periods.

    8. Do not invent policy rules or details.

    9. Do not make a final claim approval or rejection decision.
    
    10.Update the confidence_score based on the confidence you have on the response given.
                                    

    Return the result using the exact fields and allowed
    values defined in the EligibilityResult schema.

    Do not return Markdown, tables, or additional report text.
    """)


    structured_llm = llm.with_structured_output(
      EligibilityResult,
      method="json_schema"
    )

    # 3. Create LLM chain
    chain = prompt | structured_llm

    # 4. Generate response
    response = chain.invoke({
        "claim_details": claim_details,
        "policy_details": policy_details,
        "context": context
    })

    response.eligibility_status = determine_eligibility(response)

    return response


def determine_eligibility(result):

    if not result.policy_number_match:
        return "PENDING_REVIEW"

    checks = [
        result.incident_date_check,
        result.coverage_check,
        result.exclusion_check,
        result.waiting_period_check
    ]

    if "FAILED" in checks:
        return "INELIGIBLE"

    if "NOT_VERIFIED" in checks:
        return "PENDING_REVIEW"

    if result.document_completeness != "COMPLETE":
        return "PENDING_REVIEW"

    return "ELIGIBLE"