
import csv
import json
from collections import Counter
from pathlib import Path

import joblib
import numpy as np
import torch
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score,
)

from ai.features.feature_extractor import build_ml_feature_vector
from ai.models.mlp_model import CubeDistanceMLP


ROOT = Path(__file__).resolve().parents[2]

DATASET_DIR = ROOT / "data" / "ml" / "datasets"
MODEL_DIR = ROOT / "data" / "ml" / "models"

TRAINING_FILES = [
    DATASET_DIR / "exact_distance_dataset.csv",
    DATASET_DIR / "expanded_training_dataset.csv",
]

EVALUATION_FILE = (
    DATASET_DIR / "independent_evaluation_dataset.csv"
)

MODEL_PATHS = {
    "random_forest": MODEL_DIR / "expanded_random_forest.joblib",
    "gradient_boosting": MODEL_DIR / "expanded_gradient_boosting.joblib",
    "mlp": MODEL_DIR / "expanded_mlp.pth",
    "mlp_scaler": MODEL_DIR / "expanded_mlp_scaler.joblib",
}

REPORT_PATH = MODEL_DIR / "independent_evaluation_report.json"


def load_records(file_path):
    if not file_path.exists():
        raise FileNotFoundError(f"Dataset not found: {file_path}")

    with file_path.open("r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def load_training_records():
    records = []

    for file_path in TRAINING_FILES:
        records.extend(load_records(file_path))

    # Keep one record per state.
    unique = {}

    for record in records:
        state = record["state"]
        distance = int(record["distance"])

        if state in unique and unique[state] != distance:
            raise ValueError(
                f"Conflicting labels found for state: {state}"
            )

        unique[state] = distance

    return unique


def calculate_metrics(actual, predicted):
    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)

    rounded = np.rint(predicted)

    return {
        "mae": float(mean_absolute_error(actual, predicted)),
        "rmse": float(np.sqrt(mean_squared_error(actual, predicted))),
        "r2": float(r2_score(actual, predicted)),
        "rounded_accuracy": float(np.mean(rounded == actual)),
        "underestimated": int(np.sum(predicted < actual)),
        "overestimated": int(np.sum(predicted > actual)),
        "exact_predictions": int(np.sum(rounded == actual)),
        "prediction_min": float(np.min(predicted)),
        "prediction_max": float(np.max(predicted)),
    }


def print_metrics(name, metrics):
    print(f"\n{name}")
    print("-" * 60)

    print(f"MAE              : {metrics['mae']:.4f}")
    print(f"RMSE             : {metrics['rmse']:.4f}")
    print(f"R2               : {metrics['r2']:.4f}")
    print(
        f"Rounded accuracy : "
        f"{metrics['rounded_accuracy']:.2%}"
    )
    print(f"Underestimated   : {metrics['underestimated']}")
    print(f"Overestimated    : {metrics['overestimated']}")
    print(f"Exact predictions: {metrics['exact_predictions']}")
    print(
        f"Prediction range : "
        f"{metrics['prediction_min']:.4f} to "
        f"{metrics['prediction_max']:.4f}"
    )


def calculate_distance_metrics(actual, predicted):
    results = {}

    for distance in sorted(set(actual)):
        indices = [
            index
            for index, value in enumerate(actual)
            if value == distance
        ]

        distance_actual = np.asarray(actual)[indices]
        distance_predicted = np.asarray(predicted)[indices]

        metrics = calculate_metrics(
            distance_actual,
            distance_predicted
        )

        results[str(distance)] = {
            "samples": len(indices),
            **metrics,
        }

    return results


def main():
    print("CUBEMIND AI - INDEPENDENT MODEL EVALUATION")
    print("=" * 65)

    # Load independent evaluation states.
    evaluation_records = load_records(EVALUATION_FILE)

    # Load training data only for overlap checking and mean baseline.
    training_records = load_training_records()

    evaluation_states = [
        record["state"]
        for record in evaluation_records
    ]

    actual = np.asarray(
        [int(record["distance"]) for record in evaluation_records],
        dtype=int
    )

    if len(evaluation_states) != len(set(evaluation_states)):
        raise ValueError("Duplicate states found in evaluation dataset.")

    overlap = set(evaluation_states) & set(training_records)

    if overlap:
        raise ValueError(
            f"Data leakage detected: {len(overlap)} overlapping states."
        )

    print(f"Training states : {len(training_records)}")
    print(f"Evaluation states: {len(evaluation_records)}")
    print(f"Training overlap : {len(overlap)}")

    print("\nEVALUATION DISTRIBUTION")

    distribution = Counter(actual.tolist())

    for distance in sorted(distribution):
        print(
            f"Distance {distance}: "
            f"{distribution[distance]}"
        )

    # Build 335-dimensional feature vectors.
    X = np.asarray(
        [
            build_ml_feature_vector(state)
            for state in evaluation_states
        ],
        dtype=np.float32
    )

    print(f"\nFeature matrix shape: {X.shape}")

    # Mean baseline uses training labels, not evaluation labels.
    training_distances = np.asarray(
        list(training_records.values()),
        dtype=float
    )

    mean_prediction = float(np.mean(training_distances))

    predictions = {
        "mean_baseline": np.full(
            len(actual),
            mean_prediction,
            dtype=float
        )
    }

    print(f"Training mean distance: {mean_prediction:.4f}")

    # Random Forest.
    print("\nLoading Random Forest...")

    rf = joblib.load(MODEL_PATHS["random_forest"])
    predictions["random_forest"] = rf.predict(X)

    # Gradient Boosting.
    print("Loading Gradient Boosting...")

    gb = joblib.load(MODEL_PATHS["gradient_boosting"])
    predictions["gradient_boosting"] = gb.predict(X)

    # MLP.
    print("Loading MLP...")

    scaler = joblib.load(MODEL_PATHS["mlp_scaler"])

    X_scaled = scaler.transform(X)

    mlp = CubeDistanceMLP(input_size=X.shape[1])

    state_dict = torch.load(
        MODEL_PATHS["mlp"],
        map_location="cpu",
        weights_only=True
    )

    mlp.load_state_dict(state_dict)
    mlp.eval()

    with torch.no_grad():
        tensor = torch.tensor(
            X_scaled,
            dtype=torch.float32
        )

        predictions["mlp"] = (
            mlp(tensor)
            .squeeze(1)
            .numpy()
        )

    # Evaluate all models.
    report = {
        "evaluation_samples": len(actual),
        "training_samples": len(training_records),
        "training_evaluation_overlap": len(overlap),
        "distance_distribution": {
            str(k): int(v)
            for k, v in sorted(distribution.items())
        },
        "training_mean_baseline": mean_prediction,
        "models": {},
    }

    print("\n" + "=" * 65)
    print("OVERALL INDEPENDENT EVALUATION")
    print("=" * 65)

    for name, predicted in predictions.items():
        metrics = calculate_metrics(actual, predicted)

        per_distance = calculate_distance_metrics(
            actual.tolist(),
            predicted.tolist()
        )

        print_metrics(name.upper(), metrics)

        print("\nPER-DISTANCE RESULTS")

        for distance, result in per_distance.items():
            print(
                f"Distance {distance} | "
                f"Samples: {result['samples']} | "
                f"MAE: {result['mae']:.4f} | "
                f"Accuracy: {result['rounded_accuracy']:.2%}"
            )

        report["models"][name] = {
            "overall": metrics,
            "per_distance": per_distance,
        }

    # Save a report with the individual predictions too.
    report["predictions"] = []

    for index, record in enumerate(evaluation_records):
        item = {
            "state": record["state"],
            "actual_distance": int(actual[index]),
        }

        for name, predicted in predictions.items():
            item[name] = float(predicted[index])

        report["predictions"].append(item)

    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    with REPORT_PATH.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\n" + "=" * 65)
    print("INDEPENDENT EVALUATION COMPLETED")
    print(f"Report saved: {REPORT_PATH}")


if __name__ == "__main__":
    main()
