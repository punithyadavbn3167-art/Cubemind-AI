
import csv
import json
from pathlib import Path

from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


PROJECT_ROOT = Path(__file__).resolve().parents[2]

RESULTS_DIR = PROJECT_ROOT / "data" / "ml" / "benchmark_results"

INPUT_CSV = RESULTS_DIR / "adaptive_selection_dataset.csv"

OUTPUT_JSON = RESULTS_DIR / "adaptive_selector_evaluation_report.json"


FEATURE_NAMES = [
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


def load_dataset():
    with INPUT_CSV.open(
        "r",
        newline="",
        encoding="utf-8"
    ) as file:
        rows = list(csv.DictReader(file))

    if not rows:
        raise ValueError("Adaptive dataset is empty.")

    X = []
    y = []

    for row in rows:
        features = [
            float(row[name])
            for name in FEATURE_NAMES
        ]

        label = row["batch_faster"].strip().lower()

        if label not in ("true", "false"):
            raise ValueError(
                f"Invalid batch_faster label: {label}"
            )

        X.append(features)
        y.append(1 if label == "true" else 0)

    return X, y


def evaluate_model(name, model, X, y, cv):
    predictions = cross_val_predict(
        model,
        X,
        y,
        cv=cv,
        method="predict"
    )

    tn, fp, fn, tp = confusion_matrix(
        y,
        predictions,
        labels=[0, 1]
    ).ravel()

    report = {
        "accuracy": accuracy_score(y, predictions),
        "balanced_accuracy": balanced_accuracy_score(
            y,
            predictions
        ),
        "precision": precision_score(
            y,
            predictions,
            zero_division=0
        ),
        "recall": recall_score(
            y,
            predictions,
            zero_division=0
        ),
        "f1_score": f1_score(
            y,
            predictions,
            zero_division=0
        ),
        "confusion_matrix": {
            "true_negative": int(tn),
            "false_positive": int(fp),
            "false_negative": int(fn),
            "true_positive": int(tp),
        },
        "predictions": [
            int(value) for value in predictions
        ],
    }

    print(f"\n{name}")
    print("-" * 60)
    print(f"Accuracy          : {report['accuracy']:.4f}")
    print(
        f"Balanced accuracy : "
        f"{report['balanced_accuracy']:.4f}"
    )
    print(f"Precision         : {report['precision']:.4f}")
    print(f"Recall            : {report['recall']:.4f}")
    print(f"F1 score          : {report['f1_score']:.4f}")
    print(
        f"Confusion matrix  : "
        f"{report['confusion_matrix']}"
    )

    return report


def main():
    print("=" * 75)
    print("CUBEMIND AI - ADAPTIVE SELECTOR EVALUATION")
    print("=" * 75)

    X, y = load_dataset()

    positive = sum(y)
    negative = len(y) - positive

    print(f"\nTotal samples: {len(y)}")
    print(f"Batch faster : {positive}")
    print(f"Batch slower/equal: {negative}")
    print(f"Input features: {len(FEATURE_NAMES)}")

    cv = StratifiedKFold(
        n_splits=5,
        shuffle=True,
        random_state=42
    )

    models = {
        "majority_baseline": DummyClassifier(
            strategy="most_frequent"
        ),

        "logistic_regression": Pipeline([
            ("scaler", StandardScaler()),
            (
                "classifier",
                LogisticRegression(
                    C=1.0,
                    max_iter=2000,
                    random_state=42
                )
            ),
        ]),

        "random_forest": RandomForestClassifier(
            n_estimators=300,
            max_depth=3,
            min_samples_leaf=4,
            class_weight="balanced",
            random_state=42,
            n_jobs=-1
        ),
    }

    report = {
        "project": "CubeMind AI",
        "experiment": "Adaptive selector evaluation",
        "samples": len(y),
        "features": FEATURE_NAMES,
        "positive_class": "batch_faster",
        "cross_validation": {
            "method": "StratifiedKFold",
            "folds": 5,
            "shuffle": True,
            "random_state": 42,
        },
        "class_distribution": {
            "batch_faster": positive,
            "batch_slower_or_equal": negative,
        },
        "models": {},
    }

    print("\nCROSS-VALIDATION RESULTS")
    print("=" * 75)

    for name, model in models.items():
        report["models"][name] = evaluate_model(
            name,
            model,
            X,
            y,
            cv
        )

    OUTPUT_JSON.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with OUTPUT_JSON.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\nReport saved:")
    print(OUTPUT_JSON)


if __name__ == "__main__":
    main()
