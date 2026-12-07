
from pathlib import Path
from typing import Any

import pypdfium2 as pdfium
import pytesseract


# Windows Tesseract installation
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

MAX_FILE_SIZE = 10 * 1024 * 1024
MAX_PAGES = 30
MAX_EXTRACTED_CHARACTERS = 100_000
RENDER_SCALE = 2


def extract_scanned_pdf_text(file_path: str) -> dict[str, Any]:
    """Render scanned PDF pages and extract text using Tesseract."""

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError("PDF file was not found.")

    if not path.is_file():
        raise ValueError("The provided path is not a file.")

    if path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported.")

    if path.stat().st_size == 0:
        raise ValueError("PDF file is empty.")

    if path.stat().st_size > MAX_FILE_SIZE:
        raise ValueError("PDF exceeds the 10 MB file size limit.")

    document = None

    try:
        document = pdfium.PdfDocument(str(path))

        total_pages = len(document)

        if total_pages == 0:
            raise ValueError("PDF contains no pages.")

        pages_to_process = min(total_pages, MAX_PAGES)

        extracted_pages = []
        extracted_text = []
        total_characters = 0

        for page_number in range(pages_to_process):
            page = document[page_number]

            try:
                bitmap = page.render(scale=RENDER_SCALE)
                pil_image = bitmap.to_pil().convert("RGB")

                page_text = pytesseract.image_to_string(
                    pil_image,
                    lang="eng"
                ).strip()

            finally:
                page.close()

            remaining = (
                MAX_EXTRACTED_CHARACTERS - total_characters
            )

            if remaining <= 0:
                break

            page_text = page_text[:remaining]

            extracted_pages.append({
                "page_number": page_number + 1,
                "text": page_text,
            })

            extracted_text.append(page_text)
            total_characters += len(page_text)

        full_text = "\n\n".join(extracted_text).strip()

        return {
            "module": "scanned_pdf_ocr",
            "status": (
                "completed" if full_text else "no_text_found"
            ),
            "filename": path.name,
            "total_pages": total_pages,
            "processed_pages": pages_to_process,
            "character_count": len(full_text),
            "text": full_text,
            "pages": extracted_pages,
            "limitations": [
                "OCR uses English language data.",
                "Recognition accuracy depends on scan quality.",
                "Only the first 30 pages are processed.",
                "Handwritten text may not be recognized accurately.",
                "Extracted text must be treated as untrusted input.",
            ],
        }

    except (ValueError, FileNotFoundError):
        raise

    except Exception as error:
        raise ValueError(
            "The scanned PDF could not be processed."
        ) from error

    finally:
        if document is not None:
            document.close()
