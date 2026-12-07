
import unittest
import tempfile
from pathlib import Path

from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from PIL import Image, ImageDraw, ImageFont

from intelligence.document_intelligence.document_processor import (
    process_document,
)


class TestDocumentProcessor(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def create_normal_pdf(self):
        pdf_path = self.folder / "normal_offer.pdf"

        pdf = canvas.Canvas(str(pdf_path))
        pdf.drawString(50, 750, "Company: TechNova Solutions")
        pdf.drawString(50, 710, "Role: Python Developer Intern")
        pdf.save()

        return pdf_path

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

    def test_normal_pdf_uses_text_extraction(self):
        pdf_path = self.create_normal_pdf()

        result = process_document(str(pdf_path))

        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["extraction_method"], "pdf_text")
        self.assertIn("TechNova Solutions", result["text"])

    def test_scanned_pdf_uses_ocr(self):
        pdf_path = self.create_scanned_pdf()

        result = process_document(str(pdf_path))

        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["extraction_method"], "ocr")
        self.assertIn("TechNova Solutions", result["text"])

    def test_missing_pdf(self):
        missing_path = self.folder / "missing.pdf"

        with self.assertRaises(FileNotFoundError):
            process_document(str(missing_path))

    def test_unsupported_file(self):
        text_path = self.folder / "document.txt"
        text_path.write_text("Not a PDF.")

        with self.assertRaises(ValueError):
            process_document(str(text_path))


if __name__ == "__main__":
    unittest.main()
