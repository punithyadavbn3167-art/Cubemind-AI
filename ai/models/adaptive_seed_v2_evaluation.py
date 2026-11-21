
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
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


PROJECT_ROOT = Path(__file__).resolve().parents[2]
RESULTS_DIR = PROJECT_ROOT / "data" / "ml" / "benchmark_results"

INPUT_CSV = RESULTS_DIR / "adaptive_selection_dataset_v2.csv"
OUTPUT_JSON = RESULTS_DIR / "adaptive_seed_v2_evaluation_report.json"

SEEDS = [42, 123, 2026]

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
        raise ValueError(f"Expected 60 samples, found {len(rows)}")

    return rows


def make_xy(rows, feature_names):
    X = [
        [float(row[name]) for name in feature_names]
        for row in rows
    ]

    y = [
        1 if row["batch_faster"].strip().lower() == "true" else 0
        for row in rows
    ]

    return X, y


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


def calculate_metrics(actual, predicted):
    tn, fp, fn, tp = confusion_matrix(
        actual, predicted, labels=[0, 1]
    ).ravel()

    return {
        "samples": len(actual),
        "accuracy": float(accuracy_score(actual, predicted)),
        "balanced_accuracy": float(
            balanced_accuracy_score(actual, predicted)
        ),
        "precision": float(
            precision_score(actual, predicted, zero_division=0)
        ),
        "recall": float(
            recall_score(actual, predicted, zero_division=0)
        ),
        "f1_score": float(
            f1_score(actual, predicted, zero_division=0)
        ),
        "confusion_matrix": {
            "true_negative": int(tn),
            "false_positive": int(fp),
            "false_negative": int(fn),
            "true_positive": int(tp),
        },
    }


def evaluate_feature_set(rows, feature_names, feature_set_name):
    print("\n" + "=" * 75)
    print(feature_set_name)
    print(f"Features: {len(feature_names)}")
    print("=" * 75)

    predictions_by_model = {
        name: {"actual": [], "predicted": []}
        for name in make_models()
    }

    fold_reports = {}

    for test_seed in SEEDS:
        train_rows = [
            row for row in rows
            if int(row["seed"]) != test_seed
        ]

        test_rows = [
            row for row in rows
            if int(row["seed"]) == test_seed
        ]

        if len(train_rows) != 40 or len(test_rows) != 20:
            raise ValueError(
                f"Unexpected split for seed {test_seed}: "
                f"train={len(train_rows)}, test={len(test_rows)}"
            )

        X_train, y_train = make_xy(train_rows, feature_names)
        X_test, y_test = make_xy(test_rows, feature_names)

        print(
            f"\nHeld-out seed {test_seed}: "
            f"training={len(train_rows)}, testing={len(test_rows)}"
        )

        fold_reports[str(test_seed)] = {}

        for model_name, model in make_models().items():
            model.fit(X_train, y_train)
            predictions = model.predict(X_test).tolist()

            metrics = calculate_metrics(y_test, predictions)

            fold_reports[str(test_seed)][model_name] = metrics

            predictions_by_model[model_name]["actual"].extend(y_test)
            predictions_by_model[model_name]["predicted"].extend(
                predictions
            )

            print(
                f"{model_name:22s} "
                f"Accuracy={metrics['accuracy']:.4f} "
                f"Balanced={metrics['balanced_accuracy']:.4f} "
                f"F1={metrics['f1_score']:.4f}"
            )

    pooled_reports = {}

    print("\nPOOLED OUT-OF-FOLD RESULTS")
    print("-" * 75)

    for model_name, values in predictions_by_model.items():
        metrics = calculate_metrics(
            values["actual"],
            values["predicted"],
        )

        pooled_reports[model_name] = metrics

        print(f"\n{model_name}")
        print(f"Accuracy          : {metrics['accuracy']:.4f}")
        print(f"Balanced accuracy : {metrics['balanced_accuracy']:.4f}")
        print(f"Precision         : {metrics['precision']:.4f}")
        print(f"Recall            : {metrics['recall']:.4f}")
        print(f"F1 score          : {metrics['f1_score']:.4f}")
        print(f"Confusion matrix  : {metrics['confusion_matrix']}")

    return {
        "feature_count": len(feature_names),
        "features": feature_names,
        "held_out_seed_results": fold_reports,
        "pooled_out_of_fold_results": pooled_reports,
    }


def main():
    print("=" * 75)
    print("CUBEMIND AI - ADAPTIVE SELECTOR V2 SEED-HELD-OUT EVALUATION")
    print("=" * 75)

    rows = load_rows()

    print(f"\nTotal samples: {len(rows)}")
    print(f"Seeds: {SEEDS}")

    for seed in SEEDS:
        count = sum(int(row["seed"]) == seed for row in rows)
        print(f"Seed {seed}: {count} samples")

    report = {
        "project": "CubeMind AI",
        "experiment": "Adaptive selector V2 seed-held-out evaluation",
        "samples": len(rows),
        "seeds": SEEDS,
        "evaluation_method": (
            "Train on two complete seeds and test on the third"
        ),
        "feature_sets": {},
    }

    for name, feature_names in FEATURE_SETS.items():
        report["feature_sets"][name] = evaluate_feature_set(
            rows,
            feature_names,
            name,
        )

    OUTPUT_JSON.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_JSON.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\nReport saved:")
    print(OUTPUT_JSON)


if __name__ == "__main__":
    main()
