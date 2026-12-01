
import hashlib
import tempfile
import unittest

from pathlib import Path
from PIL import Image

from forensics.file_hash import (
    calculate_hashes,
    verify_integrity
)

from forensics.metadata import analyze_metadata
from forensics.frequency import analyze_frequency


class TestForensics(unittest.TestCase):

    def setUp(self):

        self.temp_dir = tempfile.TemporaryDirectory()

        self.image_path = (
            Path(self.temp_dir.name) / "test.png"
        )

        image = Image.new(
            "RGB",
            (128, 128),
            color="blue"
        )

        image.save(self.image_path)

    def tearDown(self):

        self.temp_dir.cleanup()

    def test_file_hash(self):

        result = calculate_hashes(
            str(self.image_path)
        )

        expected = hashlib.sha256(
            self.image_path.read_bytes()
        ).hexdigest()

        self.assertEqual(
            result["sha256"],
            expected
        )

    def test_integrity_verified(self):

        original_hash = calculate_hashes(
            str(self.image_path)
        )["sha256"]

        self.assertTrue(
            verify_integrity(
                str(self.image_path),
                original_hash
            )
        )

    def test_integrity_modified(self):

        original_hash = calculate_hashes(
            str(self.image_path)
        )["sha256"]

        with self.image_path.open("ab") as file:

            file.write(b"modified")

        self.assertFalse(
            verify_integrity(
                str(self.image_path),
                original_hash
            )
        )

    def test_metadata(self):

        result = analyze_metadata(
            str(self.image_path)
        )

        self.assertEqual(
            result["file_format"],
            "PNG"
        )

        self.assertEqual(result["width"], 128)
        self.assertEqual(result["height"], 128)

    def test_frequency_constant_image(self):

        with Image.open(self.image_path) as image:

            result = analyze_frequency(image)

        self.assertEqual(
            result["status"],
            "insufficient_variation"
        )

        self.assertIsNone(
            result["high_frequency_ratio"]
        )

    def test_frequency_energy_ratio(self):

        image = Image.new("L", (128, 128))

        image.putdata([
            (x + y) % 256
            for y in range(128)
            for x in range(128)
        ])

        result = analyze_frequency(image)

        total = (
            result["low_frequency_ratio"]
            + result["high_frequency_ratio"]
        )

        self.assertAlmostEqual(
            total,
            100.0,
            places=2
        )


if __name__ == "__main__":
    unittest.main()
