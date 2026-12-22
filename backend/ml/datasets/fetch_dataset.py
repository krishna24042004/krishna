import hashlib
import shutil
import urllib.request
import zipfile
from pathlib import Path


DATASET_DIR = Path(__file__).resolve().parent / "uci_phishing"
ZIP_PATH = Path(__file__).resolve().parent / "uci_phishing.zip"
SOURCE_URL = "https://archive.ics.uci.edu/static/public/327/phishing+websites.zip"
SOURCE_PAGE = "https://archive.ics.uci.edu/dataset/327/phishing+websites"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    DATASET_DIR.mkdir(parents=True, exist_ok=True)

    print(f"Downloading UCI dataset archive from {SOURCE_URL}")
    urllib.request.urlretrieve(SOURCE_URL, ZIP_PATH)

    with zipfile.ZipFile(ZIP_PATH, "r") as archive:
        archive.extractall(DATASET_DIR)

    arff_files = list(DATASET_DIR.rglob("*.arff"))
    if not arff_files:
        raise RuntimeError("The downloaded archive did not contain an ARFF dataset.")

    print(f"Downloaded archive SHA-256: {sha256(ZIP_PATH)}")
    print(f"Source page: {SOURCE_PAGE}")
    print(f"ARFF files: {', '.join(str(path) for path in arff_files)}")


if __name__ == "__main__":
    main()
