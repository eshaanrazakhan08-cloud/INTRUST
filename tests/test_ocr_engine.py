
import unittest
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from intelligence.document_intelligence.ocr_engine import (
    extract_image_text,
)


class TestOCREngine(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def create_test_image(self):
        image_path = self.folder / "internship_offer.png"

        image = Image.new("RGB", (1200, 400), "white")
        draw = ImageDraw.Draw(image)

        font = ImageFont.truetype(
    r"C:\Windows\Fonts\arial.ttf",
    36
)

        draw.text(
            (40, 50),
            "Company: TechNova Solutions",
            fill="black",
            font=font,
        )

        draw.text(
            (40, 130),
            "Role: Python Developer Intern",
            fill="black",
            font=font,
        )

        draw.text(
            (40, 210),
            "Stipend: Rs. 15000 per month",
            fill="black",
            font=font,
        )

        image.save(image_path)

        return image_path

    def test_extract_image_text(self):
        image_path = self.create_test_image()

        result = extract_image_text(str(image_path))

        self.assertEqual(result["status"], "completed")
        self.assertIn("TechNova Solutions", result["text"])
        self.assertIn("Python Developer Intern", result["text"])
        self.assertIn("15000", result["text"])

    def test_missing_image(self):
        missing_path = self.folder / "missing.png"

        with self.assertRaises(FileNotFoundError):
            extract_image_text(str(missing_path))

    def test_empty_image(self):
        empty_path = self.folder / "empty.png"
        empty_path.write_bytes(b"")

        with self.assertRaises(ValueError):
            extract_image_text(str(empty_path))

    def test_unsupported_format(self):
        text_path = self.folder / "document.txt"
        text_path.write_text("This is not an image.")

        with self.assertRaises(ValueError):
            extract_image_text(str(text_path))


if __name__ == "__main__":
    unittest.main()
