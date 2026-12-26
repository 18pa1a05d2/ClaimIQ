from app.services.document_processing.document_service import extract_document_text
def process_claim_document(file_path: str):

    extracted_pages = extract_document_text(file_path)

    return extracted_pages
