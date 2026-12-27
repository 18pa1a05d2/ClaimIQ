from pydantic import BaseModel, Field
from typing import Optional
from app.schemas.claim import DocumentExtraction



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
    DocumentExtraction
)


def extract_claim_information(extracted_documents):

    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            """
            You are an insurance document extraction assistant.

            Extract relevant information from the provided
            insurance documents.

            Instructions:
            1. Extract only information present in the documents.
            2. Do not invent or assume missing information.
            3. If a field is unavailable, return null.
            4. Identify missing fields.
            5. Do not make claim approval or rejection decisions.
            """
        ),
        (
            "human",
            """
            Extract the following information from these documents:

            {documents}
            """
        )
    ])

    chain = prompt | structured_llm

    response = chain.invoke({
        "documents": str(extracted_documents)
    })

    return response