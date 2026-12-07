
from pathlib import Path
from typing import Any

from intelligence.document_intelligence.pdf_extractor import (
    extract_pdf_text,
)

from intelligence.document_intelligence.scanned_pdf_ocr import (
    extract_scanned_pdf_text,
)


def process_document(file_path: str) -> dict[str, Any]:
    """
    Automatically extract text from a PDF.

    First attempts normal PDF text extraction.
    If no text is found, falls back to scanned PDF OCR.
    """

    path = Path(file_path)

    if path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF documents are supported.")

    # First attempt: normal PDF extraction
    normal_result = extract_pdf_text(str(path))

    if normal_result["status"] == "completed":
        return {
            "module": "document_processor",
            "status": "completed",
            "extraction_method": "pdf_text",
            "filename": normal_result["filename"],
            "text": normal_result["text"],
            "pages": normal_result["pages"],
            "character_count": normal_result["character_count"],
            "limitations": normal_result["limitations"],
        }

    # Second attempt: OCR for scanned PDFs
    ocr_result = extract_scanned_pdf_text(str(path))

    return {
        "module": "document_processor",
        "status": ocr_result["status"],
        "extraction_method": "ocr",
        "filename": ocr_result["filename"],
        "text": ocr_result["text"],
        "pages": ocr_result["pages"],
        "character_count": ocr_result["character_count"],
        "limitations": ocr_result["limitations"],
    }
