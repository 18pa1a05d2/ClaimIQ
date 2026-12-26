import fitz
import pytesseract
from PIL import Image
from io import BytesIO

def extract_text_using_ocr(file_path: str):

    document = fitz.open(file_path)

    extracted_text = []

    for page_number, page in enumerate(document):

        pix = page.get_pixmap(dpi=200)

        image = Image.open(
            BytesIO(pix.tobytes("png"))
        )

        text = pytesseract.image_to_string(image)

        extracted_text.append({
            "page": page_number + 1,
            "text": text
        })

    document.close()

    return extracted_text