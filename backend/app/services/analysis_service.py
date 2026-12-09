
import os
import tempfile
from pathlib import Path
from uuid import uuid4

from intelligence.text_analysis.offer_analyzer import analyze_offer
from intelligence.cybersecurity.url_scanner import analyze_url
from intelligence.risk_engine.risk_aggregator import aggregate_assessments
from intelligence.response_adapter import build_api_response
from intelligence.document_intelligence.document_analyzer import analyze_document
from intelligence.document_intelligence.ocr_engine import extract_image_text


MAX_FILE_SIZE = 10 * 1024 * 1024

ALLOWED_IMAGE_EXTENSIONS = {
    ".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff"
}


def run_analysis(input_type: str, content: str) -> dict:
    investigation_id = str(uuid4())

    if input_type == "url":
        assessment = analyze_url(content)
    elif input_type == "text":
        assessment = analyze_offer(content)
    else:
        raise ValueError("Unsupported input type")

    aggregated = aggregate_assessments([assessment])

    return build_api_response(
        assessment=aggregated,
        investigation_id=investigation_id,
        source_type=input_type
    )


def run_file_analysis(
    input_type: str,
    file_bytes: bytes,
    filename: str
) -> dict:
    investigation_id = str(uuid4())

    if not file_bytes:
        raise ValueError("Uploaded file is empty")

    if len(file_bytes) > MAX_FILE_SIZE:
        raise ValueError("File size exceeds the 10 MB limit")

    extension = Path(filename).suffix.lower()

    if input_type == "image":
        if extension not in ALLOWED_IMAGE_EXTENSIONS:
            raise ValueError("Unsupported image format")

    elif input_type == "pdf":
        if extension != ".pdf":
            raise ValueError("Only PDF files are supported")

    else:
        raise ValueError("Unsupported file type")

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            suffix=extension,
            delete=False
        ) as temp_file:
            temp_file.write(file_bytes)
            temp_path = temp_file.name

        if input_type == "image":
            extraction = extract_image_text(temp_path)

            if extraction.get("status") == "completed" and extraction.get("text", "").strip():
                assessment = analyze_offer(extraction["text"])
            else:
                assessment = {
                    "module": "ocr_engine",
                    "status": "no_text_found",
                    "findings": [],
                    "limitations": extraction.get("limitations", [])
                }

            source_type = "image"

        else:
            assessment = analyze_document(temp_path)
            source_type = "document"

        aggregated = aggregate_assessments([assessment])

        return build_api_response(
            assessment=aggregated,
            investigation_id=investigation_id,
            source_type=source_type
        )

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
