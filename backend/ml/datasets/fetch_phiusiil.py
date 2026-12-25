import hashlib
import urllib.request
import zipfile
from pathlib import Path


DATASET_DIR = Path(__file__).resolve().parent / "phiusiil"
ZIP_PATH = DATASET_DIR / "phiusiil.zip"
SOURCE_URL = "https://archive.ics.uci.edu/static/public/967/phiusiil+phishing+url+dataset.zip"


def main() -> None:
    DATASET_DIR.mkdir(parents=True, exist_ok=True)
    if not ZIP_PATH.exists():
        print(f"Downloading UCI PhiUSIIL URL dataset from {SOURCE_URL}")
        urllib.request.urlretrieve(SOURCE_URL, ZIP_PATH)

    with zipfile.ZipFile(ZIP_PATH) as archive:
        archive.extractall(DATASET_DIR)

    digest = hashlib.sha256(ZIP_PATH.read_bytes()).hexdigest()
    print(f"Archive SHA-256: {digest}")
    print(f"Dataset directory: {DATASET_DIR}")


if __name__ == "__main__":
    main()
