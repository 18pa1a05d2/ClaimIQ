import fitz  # PyMuPDF

def extract_pdf_text(file_path: str):

    document = fitz.open(file_path)

    extracted_text = []

    for page_number, page in enumerate(document):

        text = page.get_text()

        extracted_text.append({
            "page": page_number + 1,
            "text": text
        })

    document.close()

    return extracted_text