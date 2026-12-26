
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from app.schemas.claim import EligibilityResult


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
    You are an insurance policy analysis assistant.

    Analyze the following insurance claim using ONLY
    the provided claim details, customer policy details,
    and retrieved policy information.

    Claim Details:
    {claim_details}

    Customer Policy Details:
    {policy_details}

    Generic Policy Information Retrieved from RAG:
    {context}

    Instructions:
    - Identify relevant policy clauses.
    - Compare the claim against the retrieved policy rules.
    - Verify whether the policy was active on the incident date.
    - Compare the claim amount against the policy coverage amount.
    - Identify relevant exclusions and waiting periods, if available.
    - Identify missing information.
    - Never invent policy rules or policy details.
    - If the provided information is insufficient,
      clearly mention that.
    - Highlight any contradictions between the claim,
      customer policy details, and retrieved policy information.
    - Do not make a final claim approval or rejection decision.

    Provide your response in a structured format.
    """)

    structured_llm = llm.with_structured_output(
      EligibilityResult
    )

    # 3. Create LLM chain
    chain = prompt | structured_llm

    # 4. Generate response
    response = chain.invoke({
        "claim_details": claim_details,
        "policy_details": policy_details,
        "context": context
    })

    return response
