
import zipfile
from io import BytesIO


def extract_apk_contents(apk_data):

    """
    Extract Android APK components into memory.

    Expected input:
        Validated APK data in bytes.

    Returns:
        A dictionary containing the Android manifest
        and all available DEX files.
    """

    extracted_data = {
        "manifest": None,
        "dex_files": {}
    }

    try:

        apk_buffer = BytesIO(apk_data)

        with zipfile.ZipFile(apk_buffer, "r") as archive:

            for entry in archive.infolist():

                # Extract Android manifest.
                if entry.filename == "AndroidManifest.xml":

                    extracted_data["manifest"] = archive.read(entry)

                # Extract DEX files.
                elif (
                    entry.filename.startswith("classes")
                    and entry.filename.endswith(".dex")
                    and (
                        entry.filename == "classes.dex"
                        or entry.filename[7:-4].isdigit()
                    )
                ):

                    dex_data = archive.read(entry)

                    extracted_data["dex_files"][entry.filename] = dex_data

        if extracted_data["manifest"] is None:
            raise ValueError("AndroidManifest.xml is missing")

        if not extracted_data["dex_files"]:
            raise ValueError("No DEX files found")

        return extracted_data

    except (zipfile.BadZipFile, OSError, EOFError, RuntimeError) as error:

        raise ValueError(
            f"APK extraction failed: {error}"
        ) from error
