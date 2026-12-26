from app.services.document_processing.pdf_extractor import extract_pdf_text
from app.services.document_processing.ocr_service import extract_text_using_ocr

def extract_document_text(file_path: str):

    pages = extract_pdf_text(file_path)

    # Check whether PDF contains usable text
    has_text = any(
        page["text"].strip()
        for page in pages
    )

    if has_text:
        return pages

    return extract_text_using_ocr(file_path)