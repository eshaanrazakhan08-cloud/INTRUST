
import unittest
import tempfile
from pathlib import Path

from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from PIL import Image, ImageDraw, ImageFont

from intelligence.document_intelligence.document_analyzer import (
    analyze_document,
)


class TestDocumentAnalyzer(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def create_normal_pdf(self):
        pdf_path = self.folder / "normal_offer.pdf"

        pdf = canvas.Canvas(str(pdf_path))
        pdf.drawString(50, 780, "Company: TechNova Solutions")
        pdf.drawString(50, 750, "Role: Python Developer Intern")
        pdf.drawString(50, 720, "Recruiter: Rahul Sharma")
        pdf.drawString(50, 690, "Stipend: Rs. 15000 per month")
        pdf.drawString(50, 660, "Pay registration fee to continue.")
        pdf.save()

        return pdf_path

    def create_scanned_pdf(self):
        image_path = self.folder / "scanned_offer.png"
        pdf_path = self.folder / "scanned_offer.pdf"

        image = Image.new("RGB", (1600, 800), "white")
        draw = ImageDraw.Draw(image)

        font = ImageFont.truetype(
            r"C:\Windows\Fonts\arial.ttf", 42
        )

        lines = [
            "Company: TechNova Solutions",
            "Role: Python Developer Intern",
            "Recruiter: Rahul Sharma",
            "Stipend: Rs. 15000 per month",
            "Pay registration fee to continue.",
        ]

        for index, line in enumerate(lines):
            draw.text(
                (50, 50 + index * 130),
                line,
                fill="black",
                font=font,
            )

        image.save(image_path)

        pdf = canvas.Canvas(str(pdf_path))
        pdf.drawImage(
            ImageReader(str(image_path)),
            0, 0,
            width=595,
            height=298,
        )
        pdf.save()

        return pdf_path

    def test_normal_pdf_analysis(self):
        pdf_path = self.create_normal_pdf()

        result = analyze_document(str(pdf_path))

        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["extraction_method"], "pdf_text")

        details = result["extracted_data"]

        self.assertEqual(details["company"], "TechNova Solutions")
        self.assertEqual(details["role"], "Python Developer Intern")
        self.assertEqual(details["recruiter"], "Rahul Sharma")

        self.assertTrue(
            any(
                finding["category"] == "ADVANCE_PAYMENT"
                for finding in result["findings"]
            )
        )

    def test_scanned_pdf_analysis(self):
        pdf_path = self.create_scanned_pdf()

        result = analyze_document(str(pdf_path))

        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["extraction_method"], "ocr")

        self.assertIn(
            "TechNova Solutions",
            result["extracted_data"]["company"],
        )

    def test_missing_document(self):
        missing_path = self.folder / "missing.pdf"

        with self.assertRaises(FileNotFoundError):
            analyze_document(str(missing_path))

    def test_unsupported_document(self):
        text_path = self.folder / "document.txt"
        text_path.write_text("Not a PDF.")

        with self.assertRaises(ValueError):
            analyze_document(str(text_path))

    def test_blank_pdf(self):
        pdf_path = self.folder / "blank.pdf"

        pdf = canvas.Canvas(str(pdf_path))
        pdf.showPage()
        pdf.save()

        result = analyze_document(str(pdf_path))

        self.assertEqual(result["status"], "no_text_found")
        self.assertEqual(result["risk_level"], "UNKNOWN")
        self.assertIsNone(result["risk_score"])


if __name__ == "__main__":
    unittest.main()
