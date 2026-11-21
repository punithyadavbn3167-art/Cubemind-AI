
# CubeMind AI - Part 07.4
# Baseline Machine Learning Training

import csv
import json
from pathlib import Path
from math import sqrt

import joblib

from sklearn.ensemble import (
    RandomForestRegressor,
    GradientBoostingRegressor,
)

from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score,
)

from ai.features.feature_extractor import build_ml_feature_vector


PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATASET_PATH = (
    PROJECT_ROOT
    / "data"
    / "ml"
    / "datasets"
    / "exact_distance_dataset.csv"
)

MODEL_DIR = PROJECT_ROOT / "data" / "ml" / "models"
REPORT_PATH = MODEL_DIR / "baseline_report.json"


def load_dataset(dataset_path):
    """Load exact BFS states and construct ML feature vectors."""

    if not dataset_path.exists():
        raise FileNotFoundError(
            f"Dataset not found: {dataset_path}"
        )

    X = []
    y = []

    with dataset_path.open(
        "r",
        newline="",
        encoding="utf-8"
    ) as file:

        reader = csv.DictReader(file)

        required_columns = {"state", "distance", "label_type"}

        if not required_columns.issubset(reader.fieldnames or []):
            raise ValueError("Dataset is missing required columns.")

        for row in reader:

            # Only use trustworthy exact BFS labels.
            if row["label_type"] != "exact_bfs":
                continue

            state = row["state"]
            distance = int(row["distance"])

            features = build_ml_feature_vector(state)

            X.append(features)
            y.append(distance)

    if len(X) < 10:
        raise ValueError(
            "At least 10 exact BFS records are required."
        )

    return X, y


def evaluate_model(model, X_test, y_test):
    """Calculate regression metrics."""

    predictions = model.predict(X_test)

    mae = mean_absolute_error(y_test, predictions)
    mse = mean_squared_error(y_test, predictions)
    rmse = sqrt(mse)
    r2 = r2_score(y_test, predictions)

    return {
        "mae": float(mae),
        "rmse": float(rmse),
        "r2": float(r2),
    }


def train_baselines():
    print("\n========== CUBEMIND AI ==========")
    print("PART 07.4 - BASELINE ML TRAINING")
    print("=================================\n")

    X, y = load_dataset(DATASET_PATH)

    print(f"Dataset samples : {len(X)}")
    print(f"Input features  : {len(X[0])}")

    print("\nDistance distribution:")

    for distance in sorted(set(y)):
        print(
            f"Distance {distance}: {y.count(distance)} samples"
        )

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
    )

    print(f"\nTraining samples: {len(X_train)}")
    print(f"Testing samples : {len(X_test)}")

    models = {
        "random_forest": RandomForestRegressor(
            n_estimators=200,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1,
        ),

        "gradient_boosting": GradientBoostingRegressor(
            n_estimators=150,
            learning_rate=0.05,
            max_depth=2,
            random_state=42,
        ),
    }

    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    report = {
        "dataset": str(DATASET_PATH),
        "total_samples": len(X),
        "input_features": len(X[0]),
        "train_samples": len(X_train),
        "test_samples": len(X_test),
        "target": "exact_bfs_distance",
        "models": {},
    }

    for model_name, model in models.items():

        print(f"\nTraining {model_name}...")

        model.fit(X_train, y_train)

        metrics = evaluate_model(
            model,
            X_test,
            y_test,
        )

        model_path = MODEL_DIR / f"{model_name}.joblib"
        joblib.dump(model, model_path)

        report["models"][model_name] = {
            **metrics,
            "model_path": str(model_path),
        }

        print("Evaluation:")
        print(f"  MAE  : {metrics['mae']:.4f}")
        print(f"  RMSE : {metrics['rmse']:.4f}")
        print(f"  R2   : {metrics['r2']:.4f}")

        print(f"Model saved: {model_path}")

    with REPORT_PATH.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(report, file, indent=4)

    print("\n=================================")
    print("BASELINE TRAINING COMPLETED")
    print(f"Report saved: {REPORT_PATH}")
    print("=================================")

    return report


if __name__ == "__main__":
    train_baselines()
