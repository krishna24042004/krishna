import json
from functools import lru_cache
from pathlib import Path

import joblib
import pandas as pd

from app.services.url_service import URL_MODEL_FEATURE_COLUMNS


ML_DIR = Path(__file__).resolve().parents[2] / "ml"
MODEL_PATH = ML_DIR / "saved_models" / "phishguard_url_calibrated.joblib"
METADATA_PATH = ML_DIR / "saved_models" / "url_model_metadata.json"


@lru_cache(maxsize=1)
def _load_runtime_model():
    if not MODEL_PATH.exists():
        raise RuntimeError("The URL-based phishing model is missing. Train it with train_url_model.py.")
    if not METADATA_PATH.exists():
        raise RuntimeError("URL model metadata is missing.")
    model = joblib.load(MODEL_PATH)
    metadata = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
    if metadata.get("feature_columns") != list(URL_MODEL_FEATURE_COLUMNS):
        raise RuntimeError("The URL model feature schema does not match the scanner.")
    return model, metadata


def predict_url(features: dict) -> dict:
    model, metadata = _load_runtime_model()
    model_input = pd.DataFrame(
        [{name: features[name] for name in URL_MODEL_FEATURE_COLUMNS}],
        columns=URL_MODEL_FEATURE_COLUMNS,
    )
    probabilities = model.predict_proba(model_input)[0]
    classes = list(model.classes_)
    try:
        phishing_probability = float(probabilities[classes.index("phishing")])
        safe_probability = float(probabilities[classes.index("safe")])
    except ValueError as error:
        raise RuntimeError("The trained model is missing an expected output class.") from error

    phishing_threshold = float(metadata["phishing_threshold"])
    suspicious_threshold = float(metadata["suspicious_threshold"])
    if phishing_probability >= phishing_threshold:
        classification = "phishing"
    elif phishing_probability >= suspicious_threshold:
        classification = "suspicious"
    else:
        classification = "safe"

    return {
        "classification": classification,
        "risk_score": int(round(phishing_probability * 100)),
        "model_confidence": round(max(phishing_probability, safe_probability), 4),
        "phishing_probability": round(phishing_probability, 4),
        "safe_probability": round(safe_probability, 4),
        "policy": (
            f"URL-only calibrated classifier. Phishing >= {phishing_threshold:.2f}; "
            f"suspicious >= {suspicious_threshold:.2f}; lower values are classified safe. "
            "This is an advisory, not a safety guarantee."
        ),
        "adapter_fields": list(URL_MODEL_FEATURE_COLUMNS),
        "model_name": metadata["selected_model"],
    }
