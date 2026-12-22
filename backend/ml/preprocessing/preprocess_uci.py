import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import arff
from sklearn.model_selection import train_test_split


BACKEND_DIR = Path(__file__).resolve().parents[2]
DATASET_DIR = BACKEND_DIR / "ml" / "datasets" / "uci_phishing"
SOURCE_FILE = DATASET_DIR / "Training Dataset.arff"
OUTPUT_DIR = BACKEND_DIR / "ml" / "datasets" / "processed"


def load_arff(path: Path) -> pd.DataFrame:
    data, meta = arff.loadarff(path)
    frame = pd.DataFrame(data)

    for column in frame.columns:
        if frame[column].dtype.kind in {"S", "O"}:
            frame[column] = frame[column].map(
                lambda value: value.decode("utf-8") if isinstance(value, bytes) else str(value)
            )

    return frame


def preprocess(frame: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    if "Result" not in frame.columns:
        raise ValueError("Expected the UCI 'Result' label column.")

    original_rows = len(frame)
    frame = frame.replace(["?", "nan", "NaN"], np.nan)
    missing_count = int(frame.isna().sum().sum())
    if missing_count:
        frame = frame.dropna()

    for column in frame.columns:
        frame[column] = pd.to_numeric(frame[column], errors="raise")

    feature_columns = [column for column in frame.columns if column != "Result"]
    conflicting_labels = frame.groupby(feature_columns, dropna=False)["Result"].nunique()
    conflicting_features = conflicting_labels[conflicting_labels > 1].index
    conflicting_mask = pd.Series(False, index=frame.index)
    if len(conflicting_features):
        for feature_values in conflicting_features:
            if len(feature_columns) == 1:
                match = frame[feature_columns[0]] == feature_values
            else:
                match = pd.Series(True, index=frame.index)
                for column, value in zip(feature_columns, feature_values):
                    match &= frame[column] == value
            conflicting_mask |= match

    conflicting_rows = int(conflicting_mask.sum())
    frame = frame.loc[~conflicting_mask].copy()
    duplicate_rows = int(frame.duplicated().sum())
    frame = frame.drop_duplicates(ignore_index=True)
    deduplicated_rows = len(frame)

    result_map = {-1: "phishing", 1: "safe"}
    unknown_labels = sorted(set(frame["Result"].unique()) - set(result_map))
    if unknown_labels:
        raise ValueError(f"Unexpected UCI labels: {unknown_labels}")

    frame["class"] = frame["Result"].map(result_map)
    frame = frame.drop(columns=["Result"])

    train_frame, test_frame = train_test_split(
        frame,
        test_size=0.20,
        random_state=42,
        stratify=frame["class"],
    )
    train_frame = train_frame.sort_index()
    test_frame = test_frame.sort_index()

    feature_columns = [column for column in frame.columns if column != "class"]
    leakage_rows = int(
        pd.merge(
            train_frame[feature_columns],
            test_frame[feature_columns],
            how="inner",
        ).shape[0]
    )
    if leakage_rows:
        raise RuntimeError(f"Duplicate feature rows found across train/test split: {leakage_rows}")

    summary = {
        "source": "UCI Machine Learning Repository - Phishing Websites",
        "source_url": "https://archive.ics.uci.edu/dataset/327/phishing+websites",
        "source_file": SOURCE_FILE.name,
        "original_rows": original_rows,
        "duplicate_rows_removed": duplicate_rows,
        "conflicting_feature_rows_removed": conflicting_rows,
        "rows_after_deduplication": deduplicated_rows,
        "missing_values_removed": missing_count,
        "train_rows": len(train_frame),
        "test_rows": len(test_frame),
        "train_class_counts": train_frame["class"].value_counts().sort_index().to_dict(),
        "test_class_counts": test_frame["class"].value_counts().sort_index().to_dict(),
        "feature_count": len(feature_columns),
        "feature_columns": feature_columns,
        "label_mapping": {"-1": "phishing", "1": "safe"},
        "three_class_status": "Source is binary. A separately documented, model-based intermediate-risk policy will be added later; this preprocessing does not fabricate suspicious labels.",
        "random_seed": 42,
    }

    return frame, summary


def main() -> None:
    if not SOURCE_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found at {SOURCE_FILE}. Run fetch_dataset.py first."
        )

    frame = load_arff(SOURCE_FILE)
    processed, summary = preprocess(frame)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    processed.to_csv(OUTPUT_DIR / "phishing_features.csv", index=False)

    feature_columns = [column for column in processed.columns if column != "class"]
    train_frame, test_frame = train_test_split(
        processed,
        test_size=0.20,
        random_state=42,
        stratify=processed["class"],
    )
    train_frame.to_csv(OUTPUT_DIR / "train.csv", index=False)
    test_frame.to_csv(OUTPUT_DIR / "test.csv", index=False)

    pd.DataFrame({"feature": feature_columns}).to_csv(
        OUTPUT_DIR / "feature_columns.csv",
        index=False,
    )
    (OUTPUT_DIR / "dataset_summary.json").write_text(
        json.dumps(summary, indent=2),
        encoding="utf-8",
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
