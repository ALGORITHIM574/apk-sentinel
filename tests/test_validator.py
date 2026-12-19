
import unittest
from io import BytesIO
import zipfile

from core.validator import validate_apk


class TestAPKValidator(unittest.TestCase):

    def create_test_apk(self):
        apk_data = BytesIO()

        with zipfile.ZipFile(apk_data, "w") as archive:
            archive.writestr("AndroidManifest.xml", b"test manifest")
            archive.writestr("classes.dex", b"test dex")

        return apk_data.getvalue()

    def test_empty_data(self):
        result, message = validate_apk(b"")
        self.assertFalse(result)

    def test_invalid_zip(self):
        result, message = validate_apk(b"not an apk")
        self.assertFalse(result)

    def test_missing_manifest(self):
        apk_data = BytesIO()

        with zipfile.ZipFile(apk_data, "w") as archive:
            archive.writestr("classes.dex", b"test dex")

        result, message = validate_apk(apk_data.getvalue())
        self.assertFalse(result)

    def test_valid_archive_structure(self):
        apk_data = self.create_test_apk()

        result, message = validate_apk(apk_data)
        self.assertTrue(result)


if __name__ == "__main__":
    unittest.main()
