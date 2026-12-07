
from pathlib import Path
from typing import Any

from intelligence.document_intelligence.document_processor import (
    process_document,
)

from intelligence.text_analysis.offer_analyzer import (
    analyze_offer,
)


def analyze_document(file_path: str) -> dict[str, Any]:
    """
    Process an internship PDF and analyze its extracted text.

    Combines:
    - PDF text extraction
    - Scanned PDF OCR fallback
    - Internship detail extraction
    - Suspicious offer detection
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError("Document was not found.")

    if not path.is_file():
        raise ValueError("The provided path is not a file.")

    if path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF documents are supported.")

    # Stage 1: Extract document text
    document_result = process_document(str(path))

    extracted_text = document_result["text"]

    if not extracted_text.strip():
        return {
            "module": "document_analyzer",
            "status": "no_text_found",
            "filename": path.name,
            "extraction_method": document_result[
                "extraction_method"
            ],
            "extracted_data": None,
            "risk_score": None,
            "risk_level": "UNKNOWN",
            "findings": [],
            "limitations": [
                "No readable text was found in the document.",
                "Manual review may be required.",
            ],
        }

    # Stage 2: Analyze extracted internship content
    offer_result = analyze_offer(extracted_text)

    # Stage 3: Build unified result
    return {
        "module": "document_analyzer",
        "status": "completed",
        "filename": path.name,
        "extraction_method": document_result[
            "extraction_method"
        ],
        "character_count": document_result["character_count"],
        "extracted_data": offer_result["extracted_data"],
        "risk_score": offer_result["risk_score"],
        "risk_level": offer_result["risk_level"],
        "findings": offer_result["findings"],
        "pages": document_result["pages"],
        "limitations": (
            document_result["limitations"]
            + offer_result["limitations"]
        ),
    }
