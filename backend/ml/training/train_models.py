import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier


ML_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ML_DIR / "datasets" / "processed"
MODEL_DIR = ML_DIR / "saved_models"
TRAIN_FILE = DATA_DIR / "train.csv"
TEST_FILE = DATA_DIR / "test.csv"
RANDOM_SEED = 42


def load_data() -> tuple[pd.DataFrame, pd.Series, pd.DataFrame, pd.Series]:
    train = pd.read_csv(TRAIN_FILE)
    test = pd.read_csv(TEST_FILE)

    label_map = {"phishing": 0, "safe": 1}
    x_train = train.drop(columns=["class"])
    y_train = train["class"].map(label_map)
    x_test = test.drop(columns=["class"])
    y_test = test["class"].map(label_map)

    if y_train.isna().any() or y_test.isna().any():
        raise ValueError("The processed dataset contains an unknown class label.")

    return x_train, y_train, x_test, y_test


def build_searches() -> dict[str, GridSearchCV]:
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_SEED)

    return {
        "decision_tree": GridSearchCV(
            DecisionTreeClassifier(random_state=RANDOM_SEED),
            {
                "max_depth": [None, 10, 20],
                "min_samples_leaf": [1, 3, 5],
                "criterion": ["gini", "entropy"],
                "class_weight": [None, "balanced"],
            },
            scoring="f1_macro",
            cv=cv,
            n_jobs=-1,
            refit=True,
        ),
        "random_forest": GridSearchCV(
            RandomForestClassifier(random_state=RANDOM_SEED),
            {
                "n_estimators": [200, 400],
                "max_depth": [None, 10, 20],
                "min_samples_leaf": [1, 3],
                "class_weight": [None, "balanced"],
            },
            scoring="f1_macro",
            cv=cv,
            n_jobs=-1,
            refit=True,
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
        ),
    }


def evaluate_model(name: str, model: GridSearchCV, x_test, y_test) -> dict:
    predictions = model.predict(x_test)
    probabilities = model.predict_proba(x_test)[:, 1]
    matrix = confusion_matrix(y_test, predictions, labels=[0, 1])
    tn, fp, fn, tp = matrix.ravel()

    return {
        "model": name,
        "accuracy": float(accuracy_score(y_test, predictions)),
        "precision": float(precision_score(y_test, predictions, zero_division=0)),
        "recall": float(recall_score(y_test, predictions, zero_division=0)),
        "f1_score": float(f1_score(y_test, predictions, zero_division=0)),
        "f1_macro": float(f1_score(y_test, predictions, average="macro")),
        "roc_auc": float(roc_auc_score(y_test, probabilities)),
        "false_positive_rate": float(fp / (fp + tn)) if (fp + tn) else 0.0,
        "false_negative_rate": float(fn / (fn + tp)) if (fn + tp) else 0.0,
        "confusion_matrix": {
            "labels": ["phishing", "safe"],
            "matrix": matrix.tolist(),
        },
        "cross_validation_f1_macro": float(model.best_score_),
        "best_parameters": model.best_params_,
    }


def main() -> None:
    x_train, y_train, x_test, y_test = load_data()
    searches = build_searches()
    results = []
    fitted_models = {}

    print("Training and cross-validating three classifiers...")
    for name, search in searches.items():
        search.fit(x_train, y_train)
        fitted_models[name] = search
        result = evaluate_model(name, search, x_test, y_test)
        results.append(result)
        print(
            f"{name}: test f1={result['f1_score']:.4f}, "
            f"roc_auc={result['roc_auc']:.4f}"
        )

    comparison = pd.DataFrame(results).sort_values(
        "f1_macro",
        ascending=False,
        ignore_index=True,
    )
    selected_name = str(comparison.iloc[0]["model"])
    selected_search = fitted_models[selected_name]
    selected_model = selected_search.best_estimator_

    calibrated = CalibratedClassifierCV(
        selected_model,
        method="sigmoid",
        cv=StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_SEED),
    )
    calibrated.fit(x_train, y_train)

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(selected_model, MODEL_DIR / "phishguard_selected.joblib")
    joblib.dump(calibrated, MODEL_DIR / "phishguard_calibrated.joblib")
    comparison.to_csv(MODEL_DIR / "model_comparison.csv", index=False)

    metadata = {
        "selected_model": selected_name,
        "class_mapping": {"phishing": 0, "safe": 1},
        "train_rows": len(x_train),
        "test_rows": len(x_test),
        "random_seed": RANDOM_SEED,
        "cross_validation": "5-fold stratified",
        "selection_metric": "test macro F1",
        "probability_calibration": "sigmoid calibration over 5-fold stratified splits",
        "three_class_policy": "Not implemented; source dataset is binary. A three-class policy will require separate threshold or dataset validation and must not be inferred from these binary labels.",
        "feature_columns": list(x_train.columns),
        "model_results": results,
        "class_imbalance": {
            "train": y_train.value_counts().sort_index().to_dict(),
            "test": y_test.value_counts().sort_index().to_dict(),
        },
    }
    (MODEL_DIR / "model_metadata.json").write_text(
        json.dumps(metadata, indent=2),
        encoding="utf-8",
    )

    print(f"Selected model: {selected_name}")
    print(comparison.to_string(index=False))
    print(f"Saved artifacts under: {MODEL_DIR}")


if __name__ == "__main__":
    main()
