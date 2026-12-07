
import unittest
import tempfile
from pathlib import Path

import pypdfium2 as pdfium
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from PIL import Image, ImageDraw, ImageFont

from intelligence.document_intelligence.scanned_pdf_ocr import (
    extract_scanned_pdf_text,
)


class TestScannedPDFOCR(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def create_scanned_pdf(self):
        image_path = self.folder / "offer.png"
        pdf_path = self.folder / "scanned_offer.pdf"

        image = Image.new("RGB", (1600, 600), "white")
        draw = ImageDraw.Draw(image)

        font = ImageFont.truetype(
            r"C:\Windows\Fonts\arial.ttf", 48
        )

        draw.text(
            (50, 80),
            "Company: TechNova Solutions",
            fill="black",
            font=font,
        )

        draw.text(
            (50, 200),
            "Role: Python Developer Intern",
            fill="black",
            font=font,
        )

        draw.text(
            (50, 320),
            "Stipend: Rs. 15000 per month",
            fill="black",
            font=font,
        )

        image.save(image_path)

        pdf = canvas.Canvas(str(pdf_path))
        pdf.drawImage(
            ImageReader(str(image_path)),
            0, 0,
            width=595,
            height=223,
        )
        pdf.save()

        return pdf_path

    def test_extract_scanned_pdf_text(self):
        pdf_path = self.create_scanned_pdf()

        result = extract_scanned_pdf_text(str(pdf_path))

        self.assertEqual(result["status"], "completed")
        self.assertIn("TechNova Solutions", result["text"])
        self.assertIn("Python Developer Intern", result["text"])
        self.assertIn("15000", result["text"])

    def test_missing_pdf(self):
        missing_path = self.folder / "missing.pdf"

        with self.assertRaises(FileNotFoundError):
            extract_scanned_pdf_text(str(missing_path))

    def test_empty_pdf(self):
        empty_path = self.folder / "empty.pdf"
        empty_path.write_bytes(b"")

        with self.assertRaises(ValueError):
            extract_scanned_pdf_text(str(empty_path))

    def test_unsupported_format(self):
        text_path = self.folder / "document.txt"
        text_path.write_text("Not a PDF.")

        with self.assertRaises(ValueError):
            extract_scanned_pdf_text(str(text_path))


if __name__ == "__main__":
    unittest.main()
