
from pathlib import Path
from typing import Any
import warnings

import pytesseract
from PIL import Image, ImageOps, UnidentifiedImageError


# Windows Tesseract installation path
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

MAX_IMAGE_SIZE = 10 * 1024 * 1024  # 10 MB
MAX_IMAGE_PIXELS = 25_000_000  # 25 megapixels

ALLOWED_IMAGE_FORMATS = {
    "PNG", "JPEG", "BMP", "TIFF"
}


def extract_image_text(image_path: str) -> dict[str, Any]:
    """Extract text from an image using Tesseract OCR."""

    path = Path(image_path)

    if not path.exists():
        raise FileNotFoundError("Image file was not found.")

    if not path.is_file():
        raise ValueError("The provided path is not a file.")

    if path.suffix.lower() not in {
        ".png", ".jpg", ".jpeg", ".bmp", ".tiff", ".tif"
    }:
        raise ValueError("Unsupported image format.")

    file_size = path.stat().st_size

    if file_size == 0:
        raise ValueError("Image file is empty.")

    if file_size > MAX_IMAGE_SIZE:
        raise ValueError("Image exceeds the 10 MB size limit.")

    try:
        # Convert decompression-bomb warnings into errors.
        with warnings.catch_warnings():
            warnings.simplefilter(
                "error",
                Image.DecompressionBombWarning
            )

            # First pass: inspect and verify the actual image.
            with Image.open(path) as image:
                if image.format not in ALLOWED_IMAGE_FORMATS:
                    raise ValueError(
                        "File content does not match a supported image format."
                    )

                width, height = image.size

                if width * height > MAX_IMAGE_PIXELS:
                    raise ValueError(
                        "Image dimensions exceed the 25-megapixel limit."
                    )

                image.verify()

            # Second pass: decode and prepare the verified image.
            with Image.open(path) as image:
                image = ImageOps.exif_transpose(image)
                image = image.convert("RGB")

                extracted_text = pytesseract.image_to_string(
                    image,
                    lang="eng",
                    timeout=30
                )

    except (
        UnidentifiedImageError,
        Image.DecompressionBombError,
        Image.DecompressionBombWarning,
        OSError
    ) as error:
        raise ValueError(
            "The image file is invalid, corrupted, or unsafe to process."
        ) from error

    except RuntimeError as error:
        raise ValueError(
            "Image OCR processing failed or timed out."
        ) from error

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
