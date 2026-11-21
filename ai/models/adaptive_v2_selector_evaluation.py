
import csv
import json
from pathlib import Path

from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
)
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


PROJECT_ROOT = Path(__file__).resolve().parents[2]
RESULTS_DIR = PROJECT_ROOT / "data" / "ml" / "benchmark_results"

INPUT_CSV = RESULTS_DIR / "adaptive_selection_dataset_v2.csv"
OUTPUT_JSON = RESULTS_DIR / "adaptive_v2_selector_evaluation_report.json"

ORIGINAL_FEATURES = [
    "misplaced_stickers",
    "correct_stickers",
    "front_misplaced",
    "right_misplaced",
    "back_misplaced",
    "left_misplaced",
    "up_misplaced",
    "down_misplaced",
    "max_face_misplaced",
    "mean_face_misplaced",
    "std_face_misplaced",
]

NEW_FEATURES = [
    "misplaced_corners",
    "misplaced_edges",
    "corner_lower_bound",
    "edge_lower_bound",
    "corner_edge_ratio",
]

FEATURE_SETS = {
    "v1_original_features": ORIGINAL_FEATURES,
    "v2_all_features": ORIGINAL_FEATURES + NEW_FEATURES,
    "v2_cubie_features_only": NEW_FEATURES,
}


def load_rows():
    with INPUT_CSV.open("r", newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    if len(rows) != 60:
        raise ValueError(f"Expected 60 rows, found {len(rows)}")

    return rows


def build_data(rows, feature_names):
    X = [
        [float(row[name]) for name in feature_names]
        for row in rows
    ]

    y = [
        1 if row["batch_faster"].strip().lower() == "true" else 0
        for row in rows
    ]

    return X, y


def evaluate_model(model, X, y, cv):
    predictions = cross_val_predict(
        model,
        X,
        y,
        cv=cv,
        method="predict",
    )

    tn, fp, fn, tp = confusion_matrix(
        y, predictions, labels=[0, 1]
    ).ravel()

    return {
        "accuracy": float(accuracy_score(y, predictions)),
        "balanced_accuracy": float(balanced_accuracy_score(y, predictions)),
        "precision": float(precision_score(y, predictions, zero_division=0)),
        "recall": float(recall_score(y, predictions, zero_division=0)),
        "f1_score": float(f1_score(y, predictions, zero_division=0)),
        "confusion_matrix": {
            "true_negative": int(tn),
            "false_positive": int(fp),
            "false_negative": int(fn),
            "true_positive": int(tp),
        },
    }


def make_models():
    return {
        "majority_baseline": DummyClassifier(
            strategy="most_frequent"
        ),
        "logistic_regression": Pipeline([
            ("scaler", StandardScaler()),
            ("classifier", LogisticRegression(
                C=1.0,
                max_iter=2000,
                random_state=42,
            )),
        ]),
        "random_forest": RandomForestClassifier(
            n_estimators=300,
            max_depth=3,
            min_samples_leaf=4,
            class_weight="balanced",
            random_state=42,
            n_jobs=-1,
        ),
    }


def main():
    print("=" * 75)
    print("CUBEMIND AI - ADAPTIVE SELECTOR V1 VS V2")
    print("=" * 75)

    rows = load_rows()
    print(f"\nDataset samples: {len(rows)}")

    positive = sum(
        row["batch_faster"].strip().lower() == "true"
        for row in rows
    )
    print(f"Batch faster: {positive}")
    print(f"Batch slower/equal: {len(rows) - positive}")

    cv = StratifiedKFold(
        n_splits=5,
        shuffle=True,
        random_state=42,
    )

    report = {
        "project": "CubeMind AI",
        "experiment": "Adaptive selector V1 versus V2",
        "samples": len(rows),
        "cross_validation": {
            "method": "StratifiedKFold",
            "folds": 5,
            "shuffle": True,
            "random_state": 42,
        },
        "feature_sets": {},
    }

    for feature_set_name, feature_names in FEATURE_SETS.items():
        X, y = build_data(rows, feature_names)

        print("\n" + "=" * 75)
        print(feature_set_name)
        print(f"Input features: {len(feature_names)}")
        print("=" * 75)

        report["feature_sets"][feature_set_name] = {
            "feature_count": len(feature_names),
            "features": feature_names,
            "models": {},
        }

        for model_name, model in make_models().items():
            metrics = evaluate_model(model, X, y, cv)

            report["feature_sets"][feature_set_name]["models"][
                model_name
            ] = metrics

            print(f"\n{model_name}")
            print(f"Accuracy          : {metrics['accuracy']:.4f}")
            print(f"Balanced accuracy : {metrics['balanced_accuracy']:.4f}")
            print(f"Precision         : {metrics['precision']:.4f}")
            print(f"Recall            : {metrics['recall']:.4f}")
            print(f"F1 score          : {metrics['f1_score']:.4f}")
            print(f"Confusion matrix  : {metrics['confusion_matrix']}")

    OUTPUT_JSON.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_JSON.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\nReport saved:")
    print(OUTPUT_JSON)


if __name__ == "__main__":
    main()
