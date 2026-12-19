
import zipfile
from io import BytesIO


# Maximum APK input size: 100 MB
MAX_APK_SIZE = 2 *1024 * 1024 * 1024
MAX_UNCOMPRESSED_SIZE = 3 * 1024 * 1024 * 1024  # 500 MB


def validate_apk(apk_data):

    # 1. Check whether APK data is empty
    if not apk_data:
        return False, "APK data is empty"

    # 2. Check maximum APK size
    if len(apk_data) > MAX_APK_SIZE:
        return False, "APK exceeds maximum allowed size of 100 MB"

    # 3. Check whether APK can be opened as a ZIP archive
    try:
        apk_file = BytesIO(apk_data)

        with zipfile.ZipFile(apk_file, "r") as archive:

            # 4. Check for Android manifest
            if "AndroidManifest.xml" not in archive.namelist():
                return False, "Invalid APK: AndroidManifest.xml is missing"

            # 5. Check archive integrity
            bad_file = archive.testzip()

            if bad_file is not None:
                return False, f"Corrupted archive entry: {bad_file}"

        # 6. All current validation checks passed
        return True, "APK validation successful"

    except zipfile.BadZipFile:
        return False, "Invalid APK: not a valid ZIP archive"

    except (OSError, EOFError, RuntimeError):
        return False, "Unable to safely read APK archive"
        total_uncompressed_size = sum(
    file_info.file_size
    for file_info in archive.infolist()
)

    if total_uncompressed_size > MAX_UNCOMPRESSED_SIZE:
                  return False, "APK exceeds maximum uncompressed size"