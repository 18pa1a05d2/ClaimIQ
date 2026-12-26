from app.rag.retriever import get_retriever
from app.rag.generator import generate_response
from app.rag.document_loader import load_policy_documents
from app.rag.text_splitter import split_documents
from app.rag.vector_store import create_vector_store


def process_rag_query(claim_details, policy_details):

    # 1. Load policy documents
    documents = load_policy_documents()
    # 2. Split documents
    chunks = split_documents(documents)

    # 3. Create vector store
    create_vector_store(chunks)


    # 4. Retrieve relevant policy information
    print("process rag_query method")
    retriever = get_retriever(
        policy_id=policy_details["policy_id"]
    )

    retrieved_docs = retriever.invoke(
        claim_details["description"]
    )

    # 5. Generate response using retrieved information
    response = generate_response(
        claim_details=claim_details,
        policy_details=policy_details,
        retrieved_docs=retrieved_docs
    )

    return {
        "retrieved_documents": [
        {
            "page_content": doc.page_content,
            "metadata": doc.metadata
        }
        for doc in retrieved_docs
    ],
        "generated_response": response.model_dump(mode="json")
    }