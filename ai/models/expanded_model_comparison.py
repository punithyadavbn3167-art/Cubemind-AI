
import csv
import copy
import json
from collections import Counter
from pathlib import Path

import joblib
import numpy as np
import torch
import torch.nn as nn

from torch.utils.data import DataLoader, TensorDataset

from sklearn.ensemble import (
    RandomForestRegressor,
    GradientBoostingRegressor
)
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

from ai.features.feature_extractor import build_ml_feature_vector
from ai.models.mlp_model import CubeDistanceMLP


DATASET_PATHS = [
    Path("data/ml/datasets/exact_distance_dataset.csv"),
    Path("data/ml/datasets/expanded_training_dataset.csv")
]

HELDOUT_PATH = Path(
    "data/ml/datasets/generalization_dataset.csv"
)

MODEL_DIR = Path("data/ml/models")
REPORT_PATH = MODEL_DIR / "expanded_comparison_report.json"

RANDOM_SEED = 42
BATCH_SIZE = 64
MAX_EPOCHS = 200
PATIENCE = 20


def load_csv(path):
    records = []

    with path.open("r", newline="", encoding="utf-8") as file:
        records.extend(csv.DictReader(file))

    return records


def load_training_data():
    records = []

    for path in DATASET_PATHS:
        if not path.exists():
            raise FileNotFoundError(path)

        records.extend(load_csv(path))

    # Prevent duplicate states.
    unique_records = {}

    for row in records:
        state = row["state"]
        distance = int(row["distance"])

        if state in unique_records:
            if unique_records[state] != distance:
                raise ValueError(
                    f"Conflicting labels for state: {state}"
                )
            continue

        unique_records[state] = distance

    heldout_states = {
        row["state"] for row in load_csv(HELDOUT_PATH)
    }

    overlap = set(unique_records) & heldout_states

    if overlap:
        raise ValueError(
            f"Training/heldout leakage detected: {len(overlap)} states"
        )

    X = np.asarray([
        build_ml_feature_vector(state)
        for state in unique_records
    ], dtype=np.float32)

    y = np.asarray(
        list(unique_records.values()),
        dtype=np.int64
    )

    return X, y, list(unique_records.keys())


def load_heldout_data():
    records = load_csv(HELDOUT_PATH)

    X = np.asarray([
        build_ml_feature_vector(row["state"])
        for row in records
    ], dtype=np.float32)

    y = np.asarray(
        [int(row["distance"]) for row in records],
        dtype=np.int64
    )

    return X, y


def create_shared_split(X, y):
    """
    Keep singleton classes in training.
    Split all other classes into train/validation/test.
    """
    counts = Counter(y.tolist())

    singleton_indices = [
        i for i, label in enumerate(y)
        if counts[int(label)] == 1
    ]

    remaining_indices = [
        i for i, label in enumerate(y)
        if counts[int(label)] > 1
    ]

    train_remaining, temporary = train_test_split(
        remaining_indices,
        test_size=0.30,
        random_state=RANDOM_SEED,
        stratify=y[remaining_indices]
    )

    validation_indices, test_indices = train_test_split(
        temporary,
        test_size=0.50,
        random_state=RANDOM_SEED,
        stratify=y[temporary]
    )

    train_indices = np.asarray(
        train_remaining + singleton_indices
    )

    return (
        X[train_indices],
        X[validation_indices],
        X[test_indices],
        y[train_indices],
        y[validation_indices],
        y[test_indices]
    )


def calculate_metrics(name, predictions, actual):
    predictions = np.asarray(predictions, dtype=float)

    rounded = np.rint(predictions).astype(int)

    results = {
        "mae": float(mean_absolute_error(actual, predictions)),
        "rmse": float(
            np.sqrt(mean_squared_error(actual, predictions))
        ),
        "r2": float(r2_score(actual, predictions)),
        "rounded_accuracy": float(np.mean(rounded == actual)),
        "per_distance": {}
    }

    for distance in sorted(set(actual.tolist())):
        mask = actual == distance

        results["per_distance"][str(int(distance))] = {
            "samples": int(np.sum(mask)),
            "mae": float(
                mean_absolute_error(actual[mask], predictions[mask])
            ),
            "rounded_accuracy": float(
                np.mean(rounded[mask] == actual[mask])
            )
        }

    print(f"\n{name}")
    print("-" * 55)
    print(f"MAE              : {results['mae']:.4f}")
    print(f"RMSE             : {results['rmse']:.4f}")
    print(f"R2               : {results['r2']:.4f}")
    print(
        f"Rounded accuracy : "
        f"{results['rounded_accuracy'] * 100:.2f}%"
    )

    for distance, metrics in results["per_distance"].items():
        print(
            f"Distance {distance} | "
            f"Samples: {metrics['samples']} | "
            f"MAE: {metrics['mae']:.4f} | "
            f"Accuracy: {metrics['rounded_accuracy'] * 100:.2f}%"
        )

    return results


def train_mlp(X_train, y_train, X_val, y_val):
    scaler = StandardScaler()

    X_train_scaled = scaler.fit_transform(X_train)
    X_val_scaled = scaler.transform(X_val)

    torch.manual_seed(RANDOM_SEED)
    np.random.seed(RANDOM_SEED)

    train_counts = Counter(y_train.tolist())

    # Inverse-square-root weighting reduces dominance
    # from the most frequent distance class.
    sample_weights = np.asarray([
        1.0 / np.sqrt(train_counts[int(label)])
        for label in y_train
    ], dtype=np.float32)

    sample_weights /= sample_weights.mean()

    train_dataset = TensorDataset(
        torch.tensor(X_train_scaled, dtype=torch.float32),
        torch.tensor(y_train, dtype=torch.float32),
        torch.tensor(sample_weights, dtype=torch.float32)
    )

    loader = DataLoader(
        train_dataset,
        batch_size=BATCH_SIZE,
        shuffle=True
    )

    X_val_tensor = torch.tensor(
        X_val_scaled,
        dtype=torch.float32
    )

    y_val_tensor = torch.tensor(
        y_val,
        dtype=torch.float32
    )

    model = CubeDistanceMLP(input_size=X_train.shape[1])

    optimizer = torch.optim.Adam(
        model.parameters(),
        lr=0.001,
        weight_decay=1e-5
    )

    best_loss = float("inf")
    best_state = None
    patience_counter = 0
    best_epoch = 0

    for epoch in range(1, MAX_EPOCHS + 1):
        model.train()

        for batch_X, batch_y, batch_weights in loader:
            optimizer.zero_grad()

            predictions = model(batch_X).squeeze(1)

            individual_loss = (predictions - batch_y) ** 2
            loss = (individual_loss * batch_weights).mean()

            loss.backward()
            optimizer.step()

        model.eval()

        with torch.no_grad():
            val_predictions = model(X_val_tensor).squeeze(1)
            val_loss = nn.functional.mse_loss(
                val_predictions,
                y_val_tensor
            ).item()

        if val_loss < best_loss:
            best_loss = val_loss
            best_state = copy.deepcopy(model.state_dict())
            best_epoch = epoch
            patience_counter = 0
        else:
            patience_counter += 1

        if epoch % 10 == 0:
            print(
                f"MLP Epoch {epoch:03d} | "
                f"Validation MSE: {val_loss:.6f}"
            )

        if patience_counter >= PATIENCE:
            print(f"MLP early stopping at epoch {epoch}")
            break

    if best_state is None:
        raise RuntimeError("MLP training did not produce a model.")

    model.load_state_dict(best_state)
    model.eval()

    return model, scaler, best_epoch


def predict_mlp(model, scaler, X):
    X_scaled = scaler.transform(X)

    with torch.no_grad():
        predictions = model(
            torch.tensor(X_scaled, dtype=torch.float32)
        ).squeeze(1).numpy()

    return predictions


def main():
    print("CUBEMIND AI - EXPANDED MODEL COMPARISON")
    print("=" * 65)

    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    X, y, states = load_training_data()
    X_holdout, y_holdout = load_heldout_data()

    print(f"Training candidates : {len(y)}")
    print(f"Input features      : {X.shape[1]}")
    print(f"Heldout samples     : {len(y_holdout)}")

    print("\nTRAINING DATA DISTRIBUTION")
    for distance, count in sorted(Counter(y.tolist()).items()):
        print(f"Distance {distance}: {count}")

    (
        X_train, X_val, X_test,
        y_train, y_val, y_test
    ) = create_shared_split(X, y)

    print("\nSHARED SPLIT")
    print(f"Training   : {len(y_train)}")
    print(f"Validation : {len(y_val)}")
    print(f"Testing    : {len(y_test)}")

    results = {
        "training_samples": len(y_train),
        "validation_samples": len(y_val),
        "test_samples": len(y_test),
        "heldout_samples": len(y_holdout),
        "models": {}
    }

    # Mean baseline
    mean_prediction = np.full(
        len(y_test),
        np.mean(y_train)
    )

    results["models"]["mean_baseline_test"] = calculate_metrics(
        "MEAN BASELINE - INTERNAL TEST",
        mean_prediction,
        y_test
    )

    # Random Forest
    print("\nTraining Random Forest...")

    rf = RandomForestRegressor(
        n_estimators=200,
        min_samples_leaf=2,
        random_state=RANDOM_SEED,
        n_jobs=-1
    )

    rf.fit(X_train, y_train)

    rf_test = rf.predict(X_test)
    rf_holdout = rf.predict(X_holdout)

    results["models"]["random_forest_test"] = calculate_metrics(
        "RANDOM FOREST - INTERNAL TEST",
        rf_test,
        y_test
    )

    results["models"]["random_forest_holdout"] = calculate_metrics(
        "RANDOM FOREST - HELDOUT",
        rf_holdout,
        y_holdout
    )

    joblib.dump(
        rf,
        MODEL_DIR / "expanded_random_forest.joblib"
    )

    # Gradient Boosting
    print("\nTraining Gradient Boosting...")

    gb = GradientBoostingRegressor(
        n_estimators=150,
        learning_rate=0.05,
        max_depth=2,
        random_state=RANDOM_SEED
    )

    gb.fit(X_train, y_train)

    gb_test = gb.predict(X_test)
    gb_holdout = gb.predict(X_holdout)

    results["models"]["gradient_boosting_test"] = calculate_metrics(
        "GRADIENT BOOSTING - INTERNAL TEST",
        gb_test,
        y_test
    )

    results["models"]["gradient_boosting_holdout"] = calculate_metrics(
        "GRADIENT BOOSTING - HELDOUT",
        gb_holdout,
        y_holdout
    )

    joblib.dump(
        gb,
        MODEL_DIR / "expanded_gradient_boosting.joblib"
    )

    # MLP
    print("\nTraining MLP...")

    mlp, scaler, best_epoch = train_mlp(
        X_train, y_train,
        X_val, y_val
    )

    mlp_test = predict_mlp(mlp, scaler, X_test)
    mlp_holdout = predict_mlp(mlp, scaler, X_holdout)

    results["models"]["mlp_test"] = calculate_metrics(
        "MLP - INTERNAL TEST",
        mlp_test,
        y_test
    )

    results["models"]["mlp_holdout"] = calculate_metrics(
        "MLP - HELDOUT",
        mlp_holdout,
        y_holdout
    )

    results["mlp_best_epoch"] = best_epoch

    torch.save(
        mlp.state_dict(),
        MODEL_DIR / "expanded_mlp.pth"
    )

    joblib.dump(
        scaler,
        MODEL_DIR / "expanded_mlp_scaler.joblib"
    )

    with REPORT_PATH.open("w", encoding="utf-8") as file:
        json.dump(results, file, indent=4)

    print("\n" + "=" * 65)
    print("EXPANDED MODEL COMPARISON COMPLETED")
    print(f"Report saved: {REPORT_PATH.resolve()}")
    print("Original model files were not overwritten.")


if __name__ == "__main__":
    main()
