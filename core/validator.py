
import zipfile
from io import BytesIO


# Maximum compressed APK input size: 2 GB
MAX_APK_SIZE = 2 * 1024 * 1024 * 1024

# Maximum total uncompressed archive size: 3 GB
MAX_UNCOMPRESSED_SIZE = 3 * 1024 * 1024 * 1024


def validate_apk(apk_data):

    # 1. Check whether APK data is empty
    if not apk_data:
        return False, "APK data is empty"

    # 2. Check maximum APK input size
    if len(apk_data) > MAX_APK_SIZE:
        return False, "APK exceeds maximum allowed size of 2 GB"

    try:
        # 3. Read APK bytes in memory
        apk_file = BytesIO(apk_data)

        with zipfile.ZipFile(apk_file, "r") as archive:

            # 4. Check for Android manifest
            if "AndroidManifest.xml" not in archive.namelist():
                return False, "Invalid APK: AndroidManifest.xml is missing"

            # 5. Check total uncompressed size
            total_uncompressed_size = sum(
                file_info.file_size
                for file_info in archive.infolist()
            )

            if total_uncompressed_size > MAX_UNCOMPRESSED_SIZE:
                return False, "APK exceeds maximum uncompressed size of 3 GB"

            # 6. Check archive integrity
            bad_file = archive.testzip()

            if bad_file is not None:
                return False, f"Corrupted archive entry: {bad_file}"

        return True, "APK validation successful"

    except zipfile.BadZipFile:
        return False, "Invalid APK: not a valid ZIP archive"

    except (OSError, EOFError, RuntimeError):
        return False, "Unable to safely read APK archive"

import zipfile
from io import BytesIO


# Resource protection limits.
# These are initial configurable limits, not universal APK standards.

MAX_APK_SIZE = 2 * 1024 * 1024 * 1024
MAX_UNCOMPRESSED_SIZE = 3 * 1024 * 1024 * 1024
MAX_ARCHIVE_ENTRIES = 20_000
MAX_ENTRY_SIZE = 1 * 1024 * 1024 * 1024


def validate_apk(apk_data):

    # 1. Reject empty input.
    if not apk_data:
        return False, "APK data is empty"

    # 2. Check compressed/input size.
    if len(apk_data) > MAX_APK_SIZE:
        return False, "APK exceeds maximum input size"

    try:
        # 3. Open the APK as an in-memory ZIP archive.
        apk_file = BytesIO(apk_data)

        with zipfile.ZipFile(apk_file, "r") as archive:

            # Read archive metadata once.
            entries = archive.infolist()

            # 4. Protect against excessive archive entries.
            if len(entries) > MAX_ARCHIVE_ENTRIES:
                return False, "APK contains too many archive entries"

            # 5. Check Android APK structure.
            entry_names = {entry.filename for entry in entries}

            if "AndroidManifest.xml" not in entry_names:
                return False, "Invalid APK: AndroidManifest.xml is missing"

            if not any(
                name == "classes.dex"
                or (
                    name.startswith("classes")
                    and name.endswith(".dex")
                    and name[7:-4].isdigit()
                )
                for name in entry_names
            ):
                return False, "Invalid APK: DEX file is missing"

            # 6. Check individual and total uncompressed sizes.
            total_uncompressed_size = 0

            for entry in entries:

                if entry.file_size > MAX_ENTRY_SIZE:
                    return False, (
                        f"Archive entry exceeds maximum size: "
                        f"{entry.filename}"
                    )

                total_uncompressed_size += entry.file_size

            if total_uncompressed_size > MAX_UNCOMPRESSED_SIZE:
                return False, "APK exceeds maximum uncompressed size"

            # 7. Check archive integrity.
            bad_file = archive.testzip()

            if bad_file is not None:
                return False, f"Corrupted archive entry: {bad_file}"

        return True, "APK validation successful"

    except zipfile.BadZipFile:
        return False, "Invalid APK: not a valid ZIP archive"

    except (OSError, EOFError, RuntimeError, NotImplementedError, ValueError):
        return False, "Unable to safely read APK archive"
