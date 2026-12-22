import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from ml.training.train_url_model import choose_phishing_threshold


ML_DIR = Path(__file__).resolve().parents[1] / "ml"
MODEL_DIR = ML_DIR / "saved_models"


def test_phishing_threshold_tuning_handles_string_class_labels():
    labels = np.array(["phishing", "phishing", "safe", "safe"])
    probabilities = np.array([0.85, 0.35, 0.20, 0.10])

    threshold = choose_phishing_threshold(labels, probabilities)

    assert 0.10 <= threshold <= 0.90


def test_model_artifacts_exist_and_metadata_is_consistent():
    metadata = json.loads(
        (MODEL_DIR / "url_model_metadata.json").read_text(encoding="utf-8")
    )

    model_names = {
        "decision_tree",
        "random_forest",
        "logistic_regression",
    }
    assert metadata["selected_model"] in model_names
    assert "stratified group CV" in metadata["cross_validation"]
    assert len(metadata["feature_columns"]) > 30
    assert len(metadata["model_results"]) == 3
    assert {item["model"] for item in metadata["model_results"]} == {
        "decision_tree",
        "random_forest",
        "logistic_regression",
    }


def test_selected_and_calibrated_models_make_valid_predictions():
    test = pd.read_csv(ML_DIR / "datasets" / "processed_url" / "url_features.csv")
    features = test.head(32).loc[:, json.loads(
        (MODEL_DIR / "url_model_metadata.json").read_text(encoding="utf-8")
    )["feature_columns"]]

    selected = joblib.load(MODEL_DIR / "phishguard_url_selected.joblib")
    calibrated = joblib.load(MODEL_DIR / "phishguard_url_calibrated.joblib")

    selected_predictions = selected.predict(features)
    calibrated_probabilities = calibrated.predict_proba(features)

    assert set(selected_predictions).issubset({"phishing", "safe"})
    assert calibrated_probabilities.shape == (len(features), 2)
    assert ((calibrated_probabilities >= 0) & (calibrated_probabilities <= 1)).all()
    assert abs(calibrated_probabilities.sum(axis=1) - 1).max() < 1e-8
