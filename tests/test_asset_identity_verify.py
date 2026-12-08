import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from asset_identity_verify import compare_images, fingerprint_image  # noqa: E402


class AssetIdentityVerifyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.rgb = Image.new("RGB", (12, 8), (20, 40, 60))
        self.rgba = Image.new("RGBA", (12, 8), (20, 40, 60, 0))

    def tearDown(self):
        self.temp.cleanup()

    def test_exact_binary_copy_is_the_only_exact_success(self):
        source = self.root / "source.png"
        dest = self.root / "readback.png"
        self.rgb.save(source, format="PNG")
        dest.write_bytes(source.read_bytes())
        receipt = compare_images(source, dest)
        self.assertEqual(receipt["status"], "EXACT_BINARY_MATCH")
        self.assertTrue(receipt["exact_original_verified"])
        self.assertTrue(receipt["binary_equal"])
        self.assertTrue(receipt["pixel_samples_equal"])

    def test_pixel_identical_but_reencoded_file_is_not_exact_original(self):
        source = self.root / "source.png"
        dest = self.root / "reencoded.png"
        self.rgb.save(source, format="PNG", compress_level=1)
        self.rgb.save(dest, format="PNG", compress_level=9)
        receipt = compare_images(source, dest)
        self.assertNotEqual(source.read_bytes(), dest.read_bytes())
        self.assertEqual(receipt["status"], "PIXEL_SAMPLES_MATCH_BINARY_DIFFERENT")
        self.assertTrue(receipt["pixel_samples_equal"])
        self.assertFalse(receipt["exact_original_verified"])

    def test_pixel_identical_cross_format_copy_is_not_original(self):
        source = self.root / "source.png"
        dest = self.root / "reencoded.webp"
        self.rgb.save(source, format="PNG")
        self.rgb.save(dest, format="WEBP", lossless=True)
        receipt = compare_images(source, dest)
        self.assertEqual(receipt["status"], "PIXEL_SAMPLES_MATCH_METADATA_DIFFERENT")
        self.assertTrue(receipt["pixel_samples_equal"])
        self.assertFalse(receipt["binary_equal"])
        self.assertFalse(receipt["exact_original_verified"])

    def test_rgb_difference_with_identical_alpha_is_detected(self):
        source = self.root / "source.png"
        dest = self.root / "rgb-changed.png"
        self.rgba.save(source, format="PNG")
        changed = Image.new("RGBA", (12, 8), (21, 40, 60, 0))
        changed.save(dest, format="PNG")
        receipt = compare_images(source, dest)
        self.assertEqual(receipt["status"], "PIXEL_MISMATCH")
        self.assertFalse(receipt["pixel_samples_equal"])
        self.assertFalse(receipt["exact_original_verified"])

    def test_dimension_mismatch_fails_closed(self):
        source = self.root / "source.png"
        dest = self.root / "resized.png"
        self.rgb.save(source, format="PNG")
        Image.new("RGB", (13, 8), (20, 40, 60)).save(dest, format="PNG")
        receipt = compare_images(source, dest)
        self.assertEqual(receipt["status"], "DIMENSION_MISMATCH")
        self.assertFalse(receipt["exact_original_verified"])

    def test_wrong_extension_is_metadata_warning_not_success(self):
        source = self.root / "source.png"
        wrong_name = self.root / "copy.webp"
        self.rgb.save(source, format="PNG")
        wrong_name.write_bytes(source.read_bytes())
        receipt = compare_images(source, wrong_name)
        self.assertEqual(receipt["status"], "EXACT_BINARY_MATCH_WITH_METADATA_WARNING")
        self.assertFalse(receipt["exact_original_verified"])
        self.assertIn("destination:EXTENSION_FORMAT_MISMATCH", receipt["metadata_warnings"])

    def test_media_type_mismatch_is_not_exact_success(self):
        source = self.root / "source.png"
        dest = self.root / "readback.png"
        self.rgb.save(source, format="PNG")
        dest.write_bytes(source.read_bytes())
        receipt = compare_images(source, dest, destination_media_type="image/jpeg")
        self.assertEqual(receipt["status"], "EXACT_BINARY_MATCH_WITH_METADATA_WARNING")
        self.assertFalse(receipt["exact_original_verified"])
        self.assertIn("destination:MIME_FORMAT_MISMATCH", receipt["metadata_warnings"])

    def test_missing_destination_is_not_verified(self):
        source = self.root / "source.png"
        self.rgb.save(source, format="PNG")
        receipt = compare_images(source, self.root / "missing.png")
        self.assertEqual(receipt["status"], "NOT_VERIFIED_DESTINATION")
        self.assertFalse(receipt["exact_original_verified"])

    def test_fingerprint_contains_separate_binary_and_pixel_hashes(self):
        source = self.root / "source.png"
        self.rgb.save(source, format="PNG")
        result = fingerprint_image(source)
        self.assertEqual(len(result["binary_sha256"]), 64)
        self.assertEqual(len(result["pixel_sample_sha256_v1"]), 64)
        self.assertEqual(result["pixel_hash_algorithm"], "PALANG-PIXEL-SAMPLE-V1")
        self.assertEqual(result["decoder"]["name"], "Pillow")
        self.assertEqual(result["dimensions"], {"width": 12, "height": 8})


if __name__ == "__main__":
    unittest.main()
