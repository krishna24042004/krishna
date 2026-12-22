import json
import ipaddress
import sys
from pathlib import Path

import pandas as pd

BACKEND_DIR = Path(__file__).resolve().parents[2]
REPOSITORY_ROOT = BACKEND_DIR.parent
sys.path.insert(0, str(BACKEND_DIR))

from app.services.url_service import URL_MODEL_FEATURE_COLUMNS, extract_url_features
from app.utils.validators import URLValidationError


SOURCE_FILE = BACKEND_DIR / "ml" / "datasets" / "phiusiil" / "PhiUSIIL_Phishing_URL_Dataset.csv"
OUTPUT_DIR = BACKEND_DIR / "ml" / "datasets" / "processed_url"


def registrable_domain(hostname: str) -> str:
    try:
        return ipaddress.ip_address(hostname).compressed
    except ValueError:
        pass

    parts = hostname.lower().rstrip(".").split(".")
    if len(parts) <= 2:
        return hostname.lower()
    multipart_suffixes = {
        "co.uk", "org.uk", "ac.uk", "com.au", "net.au", "org.au",
        "co.nz", "com.br", "com.mx", "co.jp", "co.in", "com.sg",
    }
    last_two = ".".join(parts[-2:])
    if last_two in multipart_suffixes and len(parts) >= 3:
        return ".".join(parts[-3:])
    return last_two


def main() -> None:
    if not SOURCE_FILE.exists():
        raise FileNotFoundError(
            f"UCI dataset missing at {SOURCE_FILE}. Run backend\\ml\\datasets\\fetch_phiusiil.py first."
        )

    source = pd.read_csv(SOURCE_FILE, usecols=["URL", "label"])
    original_rows = len(source)
    records = []
    invalid_rows = 0

    for row in source.itertuples(index=False):
        url = str(row.URL).strip()
        try:
            features, metadata = extract_url_features(url)
        except URLValidationError:
            invalid_rows += 1
            continue

        label = int(row.label)
        if label not in {0, 1}:
            invalid_rows += 1
            continue

        record = {column: features[column] for column in URL_MODEL_FEATURE_COLUMNS}
        record.update({
            "url": metadata["submitted_url"],
            "normalized_url": metadata["normalized_url"],
            "domain_group": registrable_domain(metadata["hostname"]),
            "class": "phishing" if label == 0 else "safe",
        })
        records.append(record)

    data = pd.DataFrame.from_records(records)
    if data.empty:
        raise RuntimeError("No valid labelled URLs remained after preprocessing.")

    conflicting = data.groupby("normalized_url")["class"].nunique()
    conflict_urls = set(conflicting[conflicting > 1].index)
    conflict_rows = int(data["normalized_url"].isin(conflict_urls).sum())
    data = data.loc[~data["normalized_url"].isin(conflict_urls)]
    duplicate_rows = int(data.duplicated("normalized_url").sum())
    data = data.drop_duplicates("normalized_url").reset_index(drop=True)

    if data["class"].nunique() != 2:
        raise RuntimeError("Preprocessed URL dataset must contain phishing and safe examples.")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    data.to_csv(OUTPUT_DIR / "url_features.csv", index=False)
    summary = {
        "source": "UCI PhiUSIIL Phishing URL (Website)",
        "source_url": "https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset",
        "source_rows": original_rows,
        "valid_rows_before_deduplication": len(records),
        "invalid_rows_removed": invalid_rows,
        "conflicting_url_rows_removed": conflict_rows,
        "duplicate_url_rows_removed": duplicate_rows,
        "final_rows": len(data),
        "class_counts": data["class"].value_counts().sort_index().to_dict(),
        "feature_count": len(URL_MODEL_FEATURE_COLUMNS),
        "feature_columns": list(URL_MODEL_FEATURE_COLUMNS),
        "label_mapping": {"0": "phishing", "1": "safe"},
        "training_inputs_used": ["URL", "label"],
        "webpage_features_used": False,
        "urls_fetched_or_opened": False,
        "split_group": "Approximate registrable domain",
    }
    (OUTPUT_DIR / "dataset_summary.json").write_text(
        json.dumps(summary, indent=2),
        encoding="utf-8",
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
