
from pathlib import Path
from typing import Any

from pypdf import PdfReader
from pypdf.errors import PdfReadError


MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
MAX_PAGES = 30
MAX_EXTRACTED_CHARACTERS = 100_000


def extract_pdf_text(file_path: str) -> dict[str, Any]:
    """
    Extract text from a PDF internship offer document.

    This function reads existing PDF text.
    It does not perform OCR on scanned pages.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError("PDF file was not found.")

    if not path.is_file():
        raise ValueError("The provided path is not a file.")

    if path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported.")

    file_size = path.stat().st_size

    if file_size == 0:
        raise ValueError("The PDF file is empty.")

    if file_size > MAX_FILE_SIZE:
        raise ValueError("PDF exceeds the 10 MB file size limit.")

    try:
        reader = PdfReader(str(path), strict=False)

        if reader.is_encrypted:
            raise ValueError("Encrypted PDFs are not supported.")

        total_pages = len(reader.pages)

        if total_pages == 0:
            raise ValueError("The PDF contains no pages.")

        pages_to_process = min(total_pages, MAX_PAGES)

        extracted_pages = []
        extracted_text = []
        total_characters = 0

        for page_number in range(pages_to_process):
            page = reader.pages[page_number]

            page_text = page.extract_text() or ""
            remaining = MAX_EXTRACTED_CHARACTERS - total_characters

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

        if not full_text:
            extraction_status = "no_text_found"
        else:
            extraction_status = "completed"

        return {
            "module": "pdf_extractor",
            "status": extraction_status,
            "filename": path.name,
            "total_pages": total_pages,
            "processed_pages": pages_to_process,
            "character_count": len(full_text),
            "text": full_text,
            "pages": extracted_pages,
            "limitations": [
                "Text extraction only; OCR is not included.",
                "Scanned PDFs may not contain extractable text.",
                "Only the first 30 pages are processed.",
                "Extracted text should be treated as untrusted input.",
            ],
        }

    except PdfReadError as error:
        raise ValueError("The PDF could not be read.") from error
