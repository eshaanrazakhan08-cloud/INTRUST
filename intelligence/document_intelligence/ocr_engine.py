
from pathlib import Path
from typing import Any

import pytesseract
from PIL import Image, ImageOps, UnidentifiedImageError


# Windows Tesseract installation path
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

MAX_IMAGE_SIZE = 10 * 1024 * 1024  # 10 MB


def extract_image_text(image_path: str) -> dict[str, Any]:
    """
    Extract text from an image using Tesseract OCR.
    """

    path = Path(image_path)

    if not path.exists():
        raise FileNotFoundError("Image file was not found.")

    if not path.is_file():
        raise ValueError("The provided path is not a file.")

    if path.suffix.lower() not in {
        ".png", ".jpg", ".jpeg", ".bmp", ".tiff", ".tif"
    }:
        raise ValueError("Unsupported image format.")

    if path.stat().st_size == 0:
        raise ValueError("Image file is empty.")

    if path.stat().st_size > MAX_IMAGE_SIZE:
        raise ValueError("Image exceeds the 10 MB size limit.")

    try:
        with Image.open(path) as image:
            image = ImageOps.exif_transpose(image)
            image = image.convert("RGB")

            extracted_text = pytesseract.image_to_string(
                image,
                lang="eng"
            )

    except UnidentifiedImageError as error:
        raise ValueError("The image file could not be decoded.") from error

    extracted_text = extracted_text.strip()

    return {
        "module": "ocr_engine",
        "status": "completed" if extracted_text else "no_text_found",
        "filename": path.name,
        "character_count": len(extracted_text),
        "text": extracted_text,
        "limitations": [
            "English OCR is enabled by default.",
            "OCR accuracy depends on image quality.",
            "Handwritten text may not be recognized accurately.",
            "Extracted text must be treated as untrusted input.",
        ],
    }
