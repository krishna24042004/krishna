import pandas as pd

from ml.preprocessing.preprocess_uci import preprocess


def test_preprocess_maps_binary_labels_and_removes_duplicates():
    frame = pd.concat([
        pd.DataFrame({
            "feature_a": range(1, 11),
            "feature_b": [index % 2 for index in range(10)],
            "Result": [1] * 10,
        }),
        pd.DataFrame({
            "feature_a": range(-1, -11, -1),
            "feature_b": [index % 3 for index in range(10)],
            "Result": [-1] * 10,
        }),
    ], ignore_index=True)
    frame = pd.concat([frame, frame.iloc[:2]], ignore_index=True)

    processed, summary = preprocess(frame)

    assert set(processed["class"]) == {"safe", "phishing"}
    assert summary["duplicate_rows_removed"] >= 1
    assert summary["train_rows"] + summary["test_rows"] == summary["rows_after_deduplication"]


def test_preprocess_rejects_unknown_labels():
    frame = pd.DataFrame({
        "feature_a": [1, -1],
        "Result": [1, 0],
    })

    try:
        preprocess(frame)
    except ValueError as error:
        assert "Unexpected UCI labels" in str(error)
    else:
        raise AssertionError("Unknown labels should be rejected")
