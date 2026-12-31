
import unittest
import zipfile
from io import BytesIO

from core.validator import (
    validate_apk,
    MAX_ARCHIVE_ENTRIES,
    MAX_ENTRY_SIZE,
)


def create_test_apk(extra_entries=None):

    apk_buffer = BytesIO()

    with zipfile.ZipFile(apk_buffer, "w") as archive:

        archive.writestr("AndroidManifest.xml", b"test manifest")
        archive.writestr("classes.dex", b"test dex")

        if extra_entries:
            for name, content in extra_entries:
                archive.writestr(name, content)

    return apk_buffer.getvalue()


class TestAPKValidator(unittest.TestCase):

    def test_empty_data(self):
        valid, message = validate_apk(b"")

        self.assertFalse(valid)
        self.assertEqual(message, "APK data is empty")

    def test_invalid_zip(self):
        valid, message = validate_apk(b"not a zip archive")

        self.assertFalse(valid)
        self.assertIn("Invalid APK", message)

    def test_missing_manifest(self):

        buffer = BytesIO()

        with zipfile.ZipFile(buffer, "w") as archive:
            archive.writestr("classes.dex", b"test dex")

        valid, message = validate_apk(buffer.getvalue())

        self.assertFalse(valid)
        self.assertIn("AndroidManifest.xml", message)

    def test_missing_dex(self):

        buffer = BytesIO()

        with zipfile.ZipFile(buffer, "w") as archive:
            archive.writestr("AndroidManifest.xml", b"test manifest")

        valid, message = validate_apk(buffer.getvalue())

        self.assertFalse(valid)
        self.assertIn("DEX file", message)

    def test_valid_archive_structure(self):

        apk_data = create_test_apk()

        valid, message = validate_apk(apk_data)

        self.assertTrue(valid)
        self.assertEqual(message, "APK validation successful")

    def test_too_many_entries(self):

        extra = [
            (f"assets/file_{i}.txt", b"test")
            for i in range(MAX_ARCHIVE_ENTRIES)
        ]

        apk_data = create_test_apk(extra)

        valid, message = validate_apk(apk_data)

        self.assertFalse(valid)
        self.assertIn("too many archive entries", message)

    def test_oversized_entry(self):

        # Sparse-looking test data is compressed efficiently.
        # The validator checks declared uncompressed size.
        content = b"A" * (MAX_ENTRY_SIZE + 1)

        apk_data = create_test_apk([
            ("assets/large.bin", content)
        ])

        valid, message = validate_apk(apk_data)

        self.assertFalse(valid)
        self.assertIn("exceeds maximum size", message)


if __name__ == "__main__":
    unittest.main()
