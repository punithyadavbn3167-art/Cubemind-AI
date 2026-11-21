
import csv
import json
from pathlib import Path

from sklearn.base import clone
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    confusion_matrix,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


PROJECT_ROOT = Path(__file__).resolve().parents[2]
RESULTS_DIR = PROJECT_ROOT / "data" / "ml" / "benchmark_results"

INPUT_CSV = RESULTS_DIR / "adaptive_selection_dataset.csv"
OUTPUT_JSON = RESULTS_DIR / "adaptive_seed_evaluation_report.json"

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
        "r", newline="", encoding="utf-8"
    ) as file:
        rows = list(csv.DictReader(file))

    X = [
        [float(row[name]) for name in FEATURE_NAMES]
        for row in rows
    ]

    y = [
        1 if row["batch_faster"].strip().lower() == "true" else 0
        for row in rows
    ]

    groups = [int(row["seed"]) for row in rows]

    return X, y, groups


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
                random_state=42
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


def calculate_metrics(y_true, y_pred):
    tn, fp, fn, tp = confusion_matrix(
        y_true, y_pred, labels=[0, 1]
    ).ravel()

    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "balanced_accuracy": float(
            balanced_accuracy_score(y_true, y_pred)
        ),
        "precision": float(
            precision_score(y_true, y_pred, zero_division=0)
        ),
        "recall": float(
            recall_score(y_true, y_pred, zero_division=0)
        ),
        "f1_score": float(
            f1_score(y_true, y_pred, zero_division=0)
        ),
        "confusion_matrix": {
            "true_negative": int(tn),
            "false_positive": int(fp),
            "false_negative": int(fn),
            "true_positive": int(tp),
        },
    }


def main():
    print("=" * 75)
    print("CUBEMIND AI - SEED-HELD-OUT ADAPTIVE EVALUATION")
    print("=" * 75)

    X, y, groups = load_dataset()
    seeds = sorted(set(groups))

    print(f"\nTotal samples: {len(y)}")
    print(f"Seeds: {seeds}")
    print("Evaluation: train on two seeds, test on the third")

    models = make_models()

    report = {
        "project": "CubeMind AI",
        "experiment": "Seed-held-out adaptive selector evaluation",
        "samples": len(y),
        "features": FEATURE_NAMES,
        "held_out_seeds": {},
        "aggregate": {},
    }

    all_predictions = {
        name: [None] * len(y)
        for name in models
    }

    for held_out_seed in seeds:
        train_indices = [
            i for i, seed in enumerate(groups)
            if seed != held_out_seed
        ]

        test_indices = [
            i for i, seed in enumerate(groups)
            if seed == held_out_seed
        ]

        X_train = [X[i] for i in train_indices]
        y_train = [y[i] for i in train_indices]
        X_test = [X[i] for i in test_indices]
        y_test = [y[i] for i in test_indices]

        print("\n" + "=" * 75)
        print(f"HELD-OUT SEED: {held_out_seed}")
        print(f"Training samples: {len(train_indices)}")
        print(f"Testing samples : {len(test_indices)}")
        print("=" * 75)

        report["held_out_seeds"][str(held_out_seed)] = {
            "training_samples": len(train_indices),
            "testing_samples": len(test_indices),
            "models": {},
        }

        for name, original_model in models.items():
            model = clone(original_model)
            model.fit(X_train, y_train)

            predictions = [
                int(value) for value in model.predict(X_test)
            ]

            for index, prediction in zip(test_indices, predictions):
                all_predictions[name][index] = prediction

            metrics = calculate_metrics(y_test, predictions)

            report["held_out_seeds"][str(held_out_seed)]["models"][
                name
            ] = metrics

            print(f"\n{name}")
            print(f"Accuracy          : {metrics['accuracy']:.4f}")
            print(
                f"Balanced accuracy : "
                f"{metrics['balanced_accuracy']:.4f}"
            )
            print(f"Precision         : {metrics['precision']:.4f}")
            print(f"Recall            : {metrics['recall']:.4f}")
            print(f"F1 score          : {metrics['f1_score']:.4f}")
            print(f"Confusion matrix  : {metrics['confusion_matrix']}")

    print("\n" + "=" * 75)
    print("AGGREGATE SEED-HELD-OUT RESULTS")
    print("=" * 75)

    for name in models:
        predictions = all_predictions[name]
        metrics = calculate_metrics(y, predictions)

        report["aggregate"][name] = metrics

        print(f"\n{name}")
        print(f"Accuracy          : {metrics['accuracy']:.4f}")
        print(
            f"Balanced accuracy : "
            f"{metrics['balanced_accuracy']:.4f}"
        )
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
