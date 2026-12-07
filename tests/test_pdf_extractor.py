from reportlab.pdfgen import canvas
import unittest
import tempfile
from pathlib import Path

from pypdf import PdfWriter

from intelligence.document_intelligence.pdf_extractor import (
    extract_pdf_text,
)


class TestPDFExtractor(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def create_blank_pdf(self, filename="sample.pdf"):
        pdf_path = self.folder / filename

        writer = PdfWriter()
        writer.add_blank_page(width=595, height=842)

        with open(pdf_path, "wb") as pdf_file:
            writer.write(pdf_file)

        return pdf_path

    def test_blank_pdf(self):
        pdf_path = self.create_blank_pdf()

        result = extract_pdf_text(str(pdf_path))

        self.assertEqual(result["status"], "no_text_found")
        self.assertEqual(result["total_pages"], 1)
        self.assertEqual(result["processed_pages"], 1)

    def test_missing_file(self):
        missing_path = self.folder / "missing.pdf"

        with self.assertRaises(FileNotFoundError):
            extract_pdf_text(str(missing_path))

    def test_empty_file(self):
        empty_path = self.folder / "empty.pdf"
        empty_path.write_bytes(b"")

        with self.assertRaises(ValueError):
            extract_pdf_text(str(empty_path))

    def test_unsupported_file(self):
        text_path = self.folder / "document.txt"
        text_path.write_text("This is not a PDF.")

        with self.assertRaises(ValueError):
            extract_pdf_text(str(text_path))
    
    def test_extract_actual_pdf_text(self):
        pdf_path = self.folder / "offer.pdf"

        pdf = canvas.Canvas(str(pdf_path))
        pdf.drawString(72, 750, "Company: TechNova Solutions")
        pdf.drawString(72, 730, "Role: Python Developer Intern")
        pdf.drawString(72, 710, "Stipend: Rs. 15000 per month")
        pdf.save()

        result = extract_pdf_text(str(pdf_path))

        self.assertEqual(result["status"], "completed")
        self.assertIn("TechNova Solutions", result["text"])
        self.assertIn("Python Developer Intern", result["text"])
        self.assertIn("15000", result["text"])

if __name__ == "__main__":
    unittest.main()
