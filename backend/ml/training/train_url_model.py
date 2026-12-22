import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.frozen import FrozenEstimator
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    brier_score_loss,
    confusion_matrix,
    fbeta_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import GridSearchCV, GroupShuffleSplit, StratifiedGroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

BACKEND_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BACKEND_DIR))

from app.services.url_service import URL_MODEL_FEATURE_COLUMNS


ML_DIR = Path(__file__).resolve().parents[1]
DATA_FILE = ML_DIR / "datasets" / "processed_url" / "url_features.csv"
DATA_SUMMARY = ML_DIR / "datasets" / "processed_url" / "dataset_summary.json"
MODEL_DIR = ML_DIR / "saved_models"
RANDOM_SEED = 42


def split_by_domain(data: pd.DataFrame):
    features = data.loc[:, URL_MODEL_FEATURE_COLUMNS]
    labels = data["class"]
    groups = data["domain_group"]

    outer = GroupShuffleSplit(n_splits=1, test_size=0.20, random_state=RANDOM_SEED)
    development_idx, test_idx = next(outer.split(features, labels, groups))
    development = data.iloc[development_idx].reset_index(drop=True)
    test = data.iloc[test_idx].reset_index(drop=True)

    calibration_split = GroupShuffleSplit(
        n_splits=1,
        test_size=0.1875,
        random_state=RANDOM_SEED + 1,
    )
    training_policy_idx, calibration_idx = next(
        calibration_split.split(
            development.loc[:, URL_MODEL_FEATURE_COLUMNS],
            development["class"],
            development["domain_group"],
        )
    )
    training_policy = development.iloc[training_policy_idx].reset_index(drop=True)
    calibration = development.iloc[calibration_idx].reset_index(drop=True)

    policy_split = GroupShuffleSplit(
        n_splits=1,
        test_size=0.2307692308,
        random_state=RANDOM_SEED + 2,
    )
    train_idx, threshold_idx = next(
        policy_split.split(
            training_policy.loc[:, URL_MODEL_FEATURE_COLUMNS],
            training_policy["class"],
            training_policy["domain_group"],
        )
    )
    train = training_policy.iloc[train_idx].reset_index(drop=True)
    threshold = training_policy.iloc[threshold_idx].reset_index(drop=True)

    groups_by_split = [
        set(frame["domain_group"])
        for frame in (train, calibration, threshold, test)
    ]
    for left_index, left_groups in enumerate(groups_by_split):
        for right_groups in groups_by_split[left_index + 1:]:
            if left_groups & right_groups:
                raise RuntimeError("Domain leakage detected between train/calibration/threshold/test.")

    return train, calibration, threshold, test


def build_searches():
    cv = StratifiedGroupKFold(
        n_splits=3,
        shuffle=True,
        random_state=RANDOM_SEED,
    )
    return {
        "decision_tree": GridSearchCV(
            DecisionTreeClassifier(random_state=RANDOM_SEED),
            {
                "max_depth": [12, None],
                "min_samples_leaf": [2, 8],
                "class_weight": [None, "balanced"],
            },
            scoring="f1_macro",
            cv=cv,
            n_jobs=-1,
            refit=True,
            verbose=1,
        ),
        "random_forest": GridSearchCV(
            RandomForestClassifier(
                random_state=RANDOM_SEED,
                n_jobs=-1,
            ),
            {
                "n_estimators": [150],
                "max_depth": [None, 24],
                "min_samples_leaf": [1, 3],
                "class_weight": ["balanced"],
            },
            scoring="f1_macro",
            cv=cv,
            n_jobs=1,
            refit=True,
            verbose=1,
        ),
        "logistic_regression": GridSearchCV(
            Pipeline([
                ("scale", StandardScaler()),
                ("model", LogisticRegression(
                    random_state=RANDOM_SEED,
                    max_iter=2000,
                    solver="lbfgs",
                )),
            ]),
            {
                "model__C": [0.1, 1.0, 10.0],
                "model__class_weight": [None, "balanced"],
            },
            scoring="f1_macro",
            cv=cv,
            n_jobs=-1,
            refit=True,
            verbose=1,
        ),
    }


def choose_phishing_threshold(labels, probabilities) -> float:
    thresholds = np.arange(0.10, 0.91, 0.01)
    scores = [
        fbeta_score(
            labels,
            np.where(probabilities >= threshold, "phishing", "safe"),
            beta=2,
            pos_label="phishing",
            zero_division=0,
        )
        for threshold in thresholds
    ]
    best_index = max(
        range(len(scores)),
        key=lambda index: (scores[index], thresholds[index]),
    )
    return round(float(thresholds[best_index]), 2)


def evaluate(labels, probabilities, threshold) -> dict:
    predictions = np.where(probabilities >= threshold, "phishing", "safe")
    matrix = confusion_matrix(labels, predictions, labels=["phishing", "safe"])
    false_negative, true_positive = matrix[0, 1], matrix[0, 0]
    true_negative, false_positive = matrix[1, 1], matrix[1, 0]
    return {
        "accuracy": float(accuracy_score(labels, predictions)),
        "precision_phishing": float(precision_score(
            labels, predictions, pos_label="phishing", zero_division=0,
        )),
        "recall_phishing": float(recall_score(
            labels, predictions, pos_label="phishing", zero_division=0,
        )),
        "f1_phishing": float(f1_score(
            labels, predictions, pos_label="phishing", zero_division=0,
        )),
        "f1_macro": float(f1_score(labels, predictions, average="macro")),
        "roc_auc": float(roc_auc_score(
            (labels == "phishing").astype(int),
            probabilities,
        )),
        "brier_score": float(brier_score_loss(
            (labels == "phishing").astype(int),
            probabilities,
        )),
        "false_positive_rate": float(false_positive / max(true_negative + false_positive, 1)),
        "false_negative_rate": float(false_negative / max(false_negative + true_positive, 1)),
        "confusion_matrix": {
            "labels": ["phishing", "safe"],
            "matrix": matrix.tolist(),
        },
    }


def main() -> None:
    if not DATA_FILE.exists():
        raise FileNotFoundError(
            "Processed URL dataset is missing. Run backend\\ml\\preprocessing\\preprocess_url_dataset.py first."
        )

    data = pd.read_csv(DATA_FILE)
    dataset_summary = json.loads(DATA_SUMMARY.read_text(encoding="utf-8"))
    train, calibration, threshold_data, test = split_by_domain(data)
    searches = build_searches()
    results = []
    fitted_models = {}
    x_train = train.loc[:, URL_MODEL_FEATURE_COLUMNS]
    y_train = train["class"]

    for name, search in searches.items():
        print(f"Training {name}...")
        search.fit(x_train, y_train, groups=train["domain_group"])
        fitted_models[name] = search.best_estimator_
        results.append({
            "model": name,
            "cross_validation_f1_macro": float(search.best_score_),
            "best_parameters": search.best_params_,
        })

    selected_name = max(results, key=lambda result: result["cross_validation_f1_macro"])["model"]
    selected_model = fitted_models[selected_name]

    calibrated_model = CalibratedClassifierCV(
        FrozenEstimator(selected_model),
        method="sigmoid",
    )
    calibrated_model.fit(
        calibration.loc[:, URL_MODEL_FEATURE_COLUMNS],
        calibration["class"],
    )

    class_names = list(calibrated_model.classes_)
    phishing_index = class_names.index("phishing")
    threshold_probabilities = calibrated_model.predict_proba(
        threshold_data.loc[:, URL_MODEL_FEATURE_COLUMNS]
    )[:, phishing_index]
    phishing_threshold = choose_phishing_threshold(
        threshold_data["class"].to_numpy(),
        threshold_probabilities,
    )
    suspicious_threshold = round(max(0.10, phishing_threshold * 0.60), 2)

    test_probabilities = calibrated_model.predict_proba(
        test.loc[:, URL_MODEL_FEATURE_COLUMNS]
    )[:, phishing_index]
    test_metrics = evaluate(
        test["class"].to_numpy(),
        test_probabilities,
        phishing_threshold,
    )
    model_results = []
    for result in results:
        if result["model"] == selected_name:
            result["selected_for_runtime"] = True
        else:
            result["selected_for_runtime"] = False
        model_results.append(result)

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(selected_model, MODEL_DIR / "phishguard_url_selected.joblib", compress=3)
    joblib.dump(calibrated_model, MODEL_DIR / "phishguard_url_calibrated.joblib", compress=3)

    metadata = {
        "selected_model": selected_name,
        "dataset_source": dataset_summary["source"],
        "dataset_source_url": dataset_summary["source_url"],
        "dataset_rows": dataset_summary["final_rows"],
        "split_strategy": "Domain-grouped holdout: train, probability calibration, threshold tuning, and test groups are disjoint.",
        "split_rows": {
            "train": len(train),
            "calibration": len(calibration),
            "threshold_tuning": len(threshold_data),
            "test": len(test),
        },
        "cross_validation": "3-fold stratified group CV by approximate registrable domain",
        "selection_metric": "training cross-validation macro F1",
        "threshold_metric": "Validation F2 score, favoring phishing recall",
        "phishing_threshold": phishing_threshold,
        "suspicious_threshold": suspicious_threshold,
        "suspicious_policy": "Suspicious is an intermediate advisory band, not a separately labelled ground-truth class.",
        "feature_columns": list(URL_MODEL_FEATURE_COLUMNS),
        "model_results": model_results,
        "selected_test_metrics_at_phishing_threshold": test_metrics,
        "network_requests_during_inference_or_training": False,
        "known_limitations": [
            "URL-only lexical features cannot inspect webpage content, hosting reputation, DNS, or redirects.",
            "Dataset performance does not guarantee detection of new or targeted phishing campaigns.",
            "A safe classification is not a guarantee that a site is safe.",
        ],
    }
    (MODEL_DIR / "url_model_metadata.json").write_text(
        json.dumps(metadata, indent=2),
        encoding="utf-8",
    )
    pd.DataFrame(model_results).to_csv(MODEL_DIR / "url_model_comparison.csv", index=False)

    print(json.dumps({
        "selected_model": selected_name,
        "phishing_threshold": phishing_threshold,
        "suspicious_threshold": suspicious_threshold,
        "test_metrics": test_metrics,
        "artifacts": str(MODEL_DIR),
    }, indent=2))


if __name__ == "__main__":
    main()
