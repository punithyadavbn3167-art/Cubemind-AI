
import csv
import json
import random
from pathlib import Path

import joblib
import numpy as np
import torch

from sklearn.ensemble import (
    RandomForestRegressor,
    GradientBoostingRegressor,
)
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score,
)

from ai.features.feature_extractor import build_ml_feature_vector
from ai.models.mlp_model import CubeDistanceMLP


ROOT = Path(__file__).resolve().parents[2]

DATASET_PATH = ROOT / "data/ml/datasets/exact_distance_dataset.csv"
MODEL_DIR = ROOT / "data/ml/models"

REPORT_PATH = MODEL_DIR / "comparison_report.json"

SEED = 42
INPUT_SIZE = 335
EPOCHS = 200
PATIENCE = 20
BATCH_SIZE = 64


def set_seed():
    random.seed(SEED)
    np.random.seed(SEED)
    torch.manual_seed(SEED)


def load_dataset():

    X = []
    y = []

    with open(DATASET_PATH, "r", newline="", encoding="utf-8") as file:

        reader = csv.DictReader(file)

        for row in reader:

            if row["label_type"] != "exact_bfs":
                continue

            X.append(
                build_ml_feature_vector(row["state"])
            )

            y.append(
                int(row["distance"])
            )

    X = np.asarray(X, dtype=np.float32)
    y = np.asarray(y, dtype=np.float32)

    if len(X) == 0:
        raise ValueError("Dataset is empty.")

    return X, y


def split_data(X, y):

    indices = np.arange(len(y))

    # Retain singleton distance classes in training.
    singleton = []
    remaining = []

    for distance in np.unique(y):

        class_indices = indices[y == distance]

        if len(class_indices) < 2:
            singleton.extend(class_indices.tolist())
        else:
            remaining.extend(class_indices.tolist())

    remaining = np.asarray(remaining, dtype=int)

    train_idx, temp_idx = train_test_split(
        remaining,
        test_size=0.30,
        random_state=SEED,
        stratify=y[remaining],
    )

    val_idx, test_idx = train_test_split(
        temp_idx,
        test_size=0.50,
        random_state=SEED,
        stratify=y[temp_idx],
    )

    train_idx = np.concatenate([
        train_idx,
        np.asarray(singleton, dtype=int),
    ])

    rng = np.random.default_rng(SEED)
    rng.shuffle(train_idx)

    return (
        X[train_idx], X[val_idx], X[test_idx],
        y[train_idx], y[val_idx], y[test_idx],
    )


def evaluate_predictions(y_true, predictions):

    rounded = np.clip(
        np.rint(predictions),
        0,
        3,
    )

    results = {
        "mae": float(
            mean_absolute_error(y_true, predictions)
        ),
        "rmse": float(
            np.sqrt(mean_squared_error(y_true, predictions))
        ),
        "r2": float(
            r2_score(y_true, predictions)
        ),
        "rounded_accuracy": float(
            np.mean(rounded == y_true)
        ),
        "per_distance": {},
    }

    for distance in np.unique(y_true):

        mask = y_true == distance

        results["per_distance"][str(int(distance))] = {
            "samples": int(mask.sum()),
            "mae": float(
                mean_absolute_error(
                    y_true[mask],
                    predictions[mask],
                )
            ),
            "rounded_accuracy": float(
                np.mean(rounded[mask] == y_true[mask])
            ),
        }

    return results


def train_mlp(X_train, y_train, X_val, y_val):

    scaler = StandardScaler()

    X_train_scaled = scaler.fit_transform(
        X_train
    ).astype(np.float32)

    X_val_scaled = scaler.transform(
        X_val
    ).astype(np.float32)

    # Match the previous weighted MLP experiment.
    counts = np.bincount(y_train.astype(int))

    raw_weights = {
        distance: 1.0 / np.sqrt(count)
        for distance, count in enumerate(counts)
        if count > 0
    }

    mean_weight = np.mean(list(raw_weights.values()))

    weights = {
        distance: value / mean_weight
        for distance, value in raw_weights.items()
    }

    sample_weights = np.asarray(
        [weights[int(value)] for value in y_train],
        dtype=np.float32,
    )

    dataset = torch.utils.data.TensorDataset(
        torch.tensor(X_train_scaled),
        torch.tensor(y_train).reshape(-1, 1),
        torch.tensor(sample_weights).reshape(-1, 1),
    )

    loader = torch.utils.data.DataLoader(
        dataset,
        batch_size=BATCH_SIZE,
        shuffle=True,
    )

    model = CubeDistanceMLP(INPUT_SIZE)

    optimizer = torch.optim.Adam(
        model.parameters(),
        lr=0.001,
        weight_decay=1e-5,
    )

    X_val_tensor = torch.tensor(X_val_scaled)
    y_val_tensor = torch.tensor(y_val).reshape(-1, 1)

    best_loss = float("inf")
    best_state = None
    patience = 0

    for epoch in range(EPOCHS):

        model.train()

        for batch_X, batch_y, batch_weights in loader:

            optimizer.zero_grad()

            predictions = model(batch_X)

            loss = (
                (predictions - batch_y) ** 2
                * batch_weights
            ).mean()

            loss.backward()
            optimizer.step()

        model.eval()

        with torch.no_grad():

            val_predictions = model(X_val_tensor)

            val_loss = torch.mean(
                (val_predictions - y_val_tensor) ** 2
            ).item()

        if val_loss < best_loss:

            best_loss = val_loss

            best_state = {
                key: value.detach().clone()
                for key, value in model.state_dict().items()
            }

            patience = 0

        else:
            patience += 1

        if (epoch + 1) % 10 == 0:

            print(
                f"MLP Epoch {epoch + 1:03d} | "
                f"Validation MSE: {val_loss:.6f}"
            )

        if patience >= PATIENCE:
            print(f"MLP early stopping at epoch {epoch + 1}")
            break

    if best_state is None:
        raise RuntimeError("MLP training failed.")

    model.load_state_dict(best_state)

    return model, scaler, X_val_scaled


def main():

    set_seed()

    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    print("\nCUBEMIND AI - CONTROLLED MODEL COMPARISON")
    print("=" * 50)

    X, y = load_dataset()

    print("Dataset samples:", len(X))
    print("Input features :", X.shape[1])

    (
        X_train, X_val, X_test,
        y_train, y_val, y_test,
    ) = split_data(X, y)

    print("\nShared split:")
    print("Training  :", len(X_train))
    print("Validation:", len(X_val))
    print("Testing   :", len(X_test))

    # Mean baseline.
    mean_prediction = np.full(
        len(y_test),
        np.mean(y_train),
    )

    results = {
        "dataset_samples": len(X),
        "input_features": INPUT_SIZE,
        "split": {
            "training": len(X_train),
            "validation": len(X_val),
            "testing": len(X_test),
            "random_seed": SEED,
        },
        "models": {},
    }

    results["models"]["mean_baseline"] = (
        evaluate_predictions(y_test, mean_prediction)
    )

    # Random Forest.
    print("\nTraining Random Forest...")

    rf = RandomForestRegressor(
        n_estimators=200,
        min_samples_leaf=2,
        random_state=SEED,
        n_jobs=-1,
    )

    rf.fit(X_train, y_train)

    rf_predictions = rf.predict(X_test)

    results["models"]["random_forest"] = (
        evaluate_predictions(y_test, rf_predictions)
    )

    joblib.dump(
        rf,
        MODEL_DIR / "comparison_random_forest.joblib",
    )

    # Gradient Boosting.
    print("\nTraining Gradient Boosting...")

    gb = GradientBoostingRegressor(
        n_estimators=150,
        learning_rate=0.05,
        max_depth=2,
        random_state=SEED,
    )

    gb.fit(X_train, y_train)

    gb_predictions = gb.predict(X_test)

    results["models"]["gradient_boosting"] = (
        evaluate_predictions(y_test, gb_predictions)
    )

    joblib.dump(
        gb,
        MODEL_DIR / "comparison_gradient_boosting.joblib",
    )

    # Neural Network.
    print("\nTraining MLP...")

    mlp, scaler, _ = train_mlp(
        X_train,
        y_train,
        X_val,
        y_val,
    )

    X_test_scaled = scaler.transform(
        X_test
    ).astype(np.float32)

    mlp.eval()

    with torch.no_grad():

        mlp_predictions = (
            mlp(torch.tensor(X_test_scaled))
            .numpy()
            .flatten()
        )

    results["models"]["mlp"] = (
        evaluate_predictions(y_test, mlp_predictions)
    )

    # Save separate comparison artifacts.
    torch.save(
        mlp.state_dict(),
        MODEL_DIR / "comparison_mlp.pth",
    )

    joblib.dump(
        scaler,
        MODEL_DIR / "comparison_mlp_scaler.joblib",
    )

    # Print results.
    print("\n\nFINAL MODEL COMPARISON")
    print("=" * 75)

    print(
        f"{'Model':<22}"
        f"{'MAE':>10}"
        f"{'RMSE':>10}"
        f"{'R2':>10}"
        f"{'Accuracy':>13}"
    )

    for name, metrics in results["models"].items():

        print(
            f"{name:<22}"
            f"{metrics['mae']:>10.4f}"
            f"{metrics['rmse']:>10.4f}"
            f"{metrics['r2']:>10.4f}"
            f"{metrics['rounded_accuracy']:>12.2%}"
        )

    with open(
        REPORT_PATH,
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(results, file, indent=4)

    print("\nReport saved:", REPORT_PATH)
    print("\nComparison completed.")


if __name__ == "__main__":
    main()
