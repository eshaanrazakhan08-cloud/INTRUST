
from pathlib import Path
from typing import Any

from pypdf import PdfReader


MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
MAX_PAGES = 30
MAX_EXTRACTED_CHARACTERS = 100_000


def extract_pdf_text(file_path: str) -> dict[str, Any]:
    """Extract text from a PDF internship offer document."""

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

    # Verify the actual PDF signature.
    try:
        with path.open("rb") as pdf_file:
            header = pdf_file.read(1024)
    except OSError as error:
        raise ValueError("Unable to read the uploaded PDF.") from error

    if b"%PDF-" not in header:
        raise ValueError("File content is not a valid PDF.")

    # Parse the PDF.
    try:
        reader = PdfReader(str(path), strict=False)
    except Exception as error:
        raise ValueError("The PDF is malformed or could not be read.") from error

    if reader.is_encrypted:
        raise ValueError("Encrypted PDFs are not supported.")

    try:
        total_pages = len(reader.pages)

        if total_pages == 0:
            raise ValueError("The PDF contains no pages.")

        pages_to_process = min(total_pages, MAX_PAGES)

        extracted_pages = []
        extracted_text = []
        total_characters = 0
        processed_pages = 0

        for page_number in range(pages_to_process):
            remaining = MAX_EXTRACTED_CHARACTERS - total_characters

            if remaining <= 0:
                break

            page_text = reader.pages[page_number].extract_text() or ""
            page_text = page_text[:remaining]

            extracted_pages.append({
                "page_number": page_number + 1,
                "text": page_text,
            })

            extracted_text.append(page_text)
            total_characters += len(page_text)
            processed_pages += 1

        full_text = "\n\n".join(extracted_text).strip()

    except ValueError:
        raise
    except Exception as error:
        raise ValueError(
            "An error occurred while extracting PDF content."
        ) from error

    return {
        "module": "pdf_extractor",
        "status": "completed" if full_text else "no_text_found",
        "filename": path.name,
        "total_pages": total_pages,
        "processed_pages": processed_pages,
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
