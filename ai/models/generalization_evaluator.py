
import csv
import json
from pathlib import Path

import joblib
import numpy as np
import torch

from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from ai.features.feature_extractor import build_ml_feature_vector
from ai.models.mlp_model import CubeDistanceMLP


DATASET_PATH = Path("data/ml/datasets/generalization_dataset.csv")
MODEL_DIR = Path("data/ml/models")
REPORT_PATH = MODEL_DIR / "generalization_report.json"


def load_dataset():
    records = []

    with DATASET_PATH.open("r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            records.append({
                "state": row["state"],
                "distance": int(row["distance"])
            })

    if not records:
        raise ValueError("Generalization dataset is empty.")

    return records


def load_models():
    random_forest = joblib.load(
        MODEL_DIR / "comparison_random_forest.joblib"
    )

    gradient_boosting = joblib.load(
        MODEL_DIR / "comparison_gradient_boosting.joblib"
    )

    scaler = joblib.load(
        MODEL_DIR / "comparison_mlp_scaler.joblib"
    )

    mlp = CubeDistanceMLP(input_size=335)

    state_dict = torch.load(
        MODEL_DIR / "comparison_mlp.pth",
        map_location="cpu",
        weights_only=True
    )

    mlp.load_state_dict(state_dict)
    mlp.eval()

    return {
        "random_forest": random_forest,
        "gradient_boosting": gradient_boosting,
        "mlp": mlp,
        "scaler": scaler
    }


def evaluate_model(name, predictions, actual):
    predictions = np.asarray(predictions, dtype=float)

    mae = mean_absolute_error(actual, predictions)
    rmse = np.sqrt(mean_squared_error(actual, predictions))
    r2 = r2_score(actual, predictions)

    rounded = np.rint(predictions).astype(int)
    rounded_accuracy = np.mean(rounded == actual)

    underestimation = np.sum(predictions < actual)

    print(f"\n{name.upper()}")
    print("-" * 55)
    print(f"MAE                 : {mae:.4f}")
    print(f"RMSE                : {rmse:.4f}")
    print(f"R2                  : {r2:.4f}")
    print(f"Rounded accuracy    : {rounded_accuracy * 100:.2f}%")
    print(f"Underestimated      : {underestimation}/{len(actual)}")
    print(f"Prediction range    : {predictions.min():.4f} to {predictions.max():.4f}")

    per_distance = {}

    for distance in sorted(set(actual)):
        mask = actual == distance

        class_mae = mean_absolute_error(
            actual[mask],
            predictions[mask]
        )

        class_accuracy = np.mean(
            rounded[mask] == actual[mask]
        )

        per_distance[str(int(distance))] = {
            "samples": int(np.sum(mask)),
            "mae": float(class_mae),
            "rounded_accuracy": float(class_accuracy)
        }

        print(
            f"Distance {distance} | "
            f"Samples: {np.sum(mask)} | "
            f"MAE: {class_mae:.4f} | "
            f"Accuracy: {class_accuracy * 100:.2f}%"
        )

    return {
        "mae": float(mae),
        "rmse": float(rmse),
        "r2": float(r2),
        "rounded_accuracy": float(rounded_accuracy),
        "underestimated": int(underestimation),
        "prediction_min": float(predictions.min()),
        "prediction_max": float(predictions.max()),
        "per_distance": per_distance
    }


def main():
    print("CUBEMIND AI - UNSEEN STATE EVALUATION")
    print("=" * 65)

    records = load_dataset()
    models = load_models()

    X = np.asarray([
        build_ml_feature_vector(record["state"])
        for record in records
    ], dtype=np.float32)

    y = np.asarray([
        record["distance"]
        for record in records
    ], dtype=int)

    print(f"Evaluation samples : {len(records)}")
    print(f"Feature count      : {X.shape[1]}")
    print(f"Actual distances   : {sorted(set(y))}")

    results = {}

    # Random Forest
    print("\nEvaluating Random Forest...")
    rf_predictions = models["random_forest"].predict(X)

    results["random_forest"] = evaluate_model(
        "Random Forest",
        rf_predictions,
        y
    )

    # Gradient Boosting
    print("\nEvaluating Gradient Boosting...")
    gb_predictions = models["gradient_boosting"].predict(X)

    results["gradient_boosting"] = evaluate_model(
        "Gradient Boosting",
        gb_predictions,
        y
    )

    # MLP
    print("\nEvaluating MLP...")

    X_scaled = models["scaler"].transform(X)

    with torch.no_grad():
        mlp_predictions = (
            models["mlp"](
                torch.tensor(X_scaled, dtype=torch.float32)
            )
            .squeeze(1)
            .numpy()
        )

    results["mlp"] = evaluate_model(
        "MLP",
        mlp_predictions,
        y
    )

    # Individual prediction inspection
    print("\nINDIVIDUAL PREDICTIONS")
    print("=" * 65)
    print(
        f"{'Sample':<10}"
        f"{'Actual':<10}"
        f"{'RF':<12}"
        f"{'GB':<12}"
        f"{'MLP':<12}"
    )

    for i in range(len(y)):
        print(
            f"{i + 1:<10}"
            f"{y[i]:<10}"
            f"{rf_predictions[i]:<12.3f}"
            f"{gb_predictions[i]:<12.3f}"
            f"{mlp_predictions[i]:<12.3f}"
        )

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)

    report = {
        "evaluation_samples": len(records),
        "actual_distance_range": [
            int(y.min()),
            int(y.max())
        ],
        "models": results
    }

    with REPORT_PATH.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\n" + "=" * 65)
    print(f"Report saved: {REPORT_PATH.resolve()}")
    print("Generalization evaluation completed.")


if __name__ == "__main__":
    main()
