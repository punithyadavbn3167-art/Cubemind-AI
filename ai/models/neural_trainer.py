
import csv
import json
import random
from collections import Counter
from pathlib import Path

import joblib
import numpy as np
import torch
import torch.nn as nn

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score,
)

from ai.features.feature_extractor import build_ml_feature_vector
from ai.models.mlp_model import CubeDistanceMLP


# --------------------------------------------------
# PATHS
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[2]

DATASET_PATH = ROOT / "data/ml/datasets/exact_distance_dataset.csv"
MODEL_DIR = ROOT / "data/ml/models"

MODEL_PATH = MODEL_DIR / "cube_distance_mlp.pth"
SCALER_PATH = MODEL_DIR / "mlp_scaler.joblib"
REPORT_PATH = MODEL_DIR / "neural_report.json"


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

RANDOM_SEED = 42
EPOCHS = 200
BATCH_SIZE = 64
LEARNING_RATE = 0.001
PATIENCE = 20

INPUT_SIZE = 335

# Inverse-square-root weighting gives rare distances
# more influence without using extremely large weights.
CLASS_WEIGHT_POWER = 0.5


# --------------------------------------------------
# REPRODUCIBILITY
# --------------------------------------------------

def set_seed(seed=RANDOM_SEED):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


# --------------------------------------------------
# LOAD DATASET
# --------------------------------------------------

def load_dataset():

    states = []
    distances = []

    with open(DATASET_PATH, "r", newline="", encoding="utf-8") as file:

        reader = csv.DictReader(file)

        for row in reader:

            if row["label_type"] != "exact_bfs":
                continue

            state = row["state"]
            distance = int(row["distance"])

            features = build_ml_feature_vector(state)

            if len(features) != INPUT_SIZE:
                raise ValueError(
                    f"Expected {INPUT_SIZE} features, "
                    f"got {len(features)}"
                )

            states.append(features)
            distances.append(distance)

    X = np.asarray(states, dtype=np.float32)
    y = np.asarray(distances, dtype=np.float32)

    if len(X) == 0:
        raise ValueError("No exact_bfs records found.")

    return X, y


# --------------------------------------------------
# DATASET SPLIT
# --------------------------------------------------

def split_dataset(X, y):

    """
    Keep singleton classes in training.

    This dataset has only one distance-0 sample.
    Therefore, it cannot be independently represented
    in training, validation and testing.

    The other distance classes are stratified.
    """

    all_indices = np.arange(len(y))

    singleton_indices = []
    remaining_indices = []

    for distance in np.unique(y):

        class_indices = all_indices[y == distance]

        if len(class_indices) < 2:
            singleton_indices.extend(class_indices.tolist())
        else:
            remaining_indices.extend(class_indices.tolist())

    remaining_indices = np.asarray(
        remaining_indices,
        dtype=int
    )

    train_indices, temp_indices = train_test_split(
        remaining_indices,
        test_size=0.30,
        random_state=RANDOM_SEED,
        stratify=y[remaining_indices],
    )

    val_indices, test_indices = train_test_split(
        temp_indices,
        test_size=0.50,
        random_state=RANDOM_SEED,
        stratify=y[temp_indices],
    )

    # Preserve singleton examples in training.
    train_indices = np.concatenate([
        train_indices,
        np.asarray(singleton_indices, dtype=int)
    ])

    rng = np.random.default_rng(RANDOM_SEED)
    rng.shuffle(train_indices)

    return (
        X[train_indices],
        X[val_indices],
        X[test_indices],
        y[train_indices],
        y[val_indices],
        y[test_indices],
    )


# --------------------------------------------------
# CLASS WEIGHTS
# --------------------------------------------------

def calculate_class_weights(y_train):

    counts = Counter(y_train.astype(int))

    raw_weights = {
        distance: 1.0 / (count ** CLASS_WEIGHT_POWER)
        for distance, count in counts.items()
    }

    mean_weight = np.mean(list(raw_weights.values()))

    normalized_weights = {
        distance: weight / mean_weight
        for distance, weight in raw_weights.items()
    }

    print("\nTRAINING CLASS WEIGHTS")
    print("-" * 40)

    for distance in sorted(counts):
        print(
            f"Distance {distance} | "
            f"Samples: {counts[distance]} | "
            f"Weight: {normalized_weights[distance]:.4f}"
        )

    return normalized_weights


# --------------------------------------------------
# TRAIN MODEL
# --------------------------------------------------

def train_model(
    model,
    X_train,
    y_train,
    X_val,
    y_val,
    class_weights,
):

    optimizer = torch.optim.Adam(
        model.parameters(),
        lr=LEARNING_RATE,
        weight_decay=1e-5,
    )

    sample_weights = np.asarray(
        [
            class_weights[int(distance)]
            for distance in y_train
        ],
        dtype=np.float32,
    )

    train_dataset = torch.utils.data.TensorDataset(
        torch.tensor(X_train, dtype=torch.float32),
        torch.tensor(y_train, dtype=torch.float32).reshape(-1, 1),
        torch.tensor(sample_weights, dtype=torch.float32).reshape(-1, 1),
    )

    train_loader = torch.utils.data.DataLoader(
        train_dataset,
        batch_size=BATCH_SIZE,
        shuffle=True,
    )

    X_val_tensor = torch.tensor(
        X_val,
        dtype=torch.float32
    )

    y_val_tensor = torch.tensor(
        y_val,
        dtype=torch.float32
    ).reshape(-1, 1)

    best_val_loss = float("inf")
    best_state = None
    patience_counter = 0

    for epoch in range(EPOCHS):

        model.train()

        total_train_loss = 0.0

        for batch_X, batch_y, batch_weights in train_loader:

            optimizer.zero_grad()

            predictions = model(batch_X)

            individual_losses = (
                predictions - batch_y
            ) ** 2

            weighted_loss = (
                individual_losses * batch_weights
            ).mean()

            weighted_loss.backward()

            optimizer.step()

            total_train_loss += (
                weighted_loss.item() * len(batch_X)
            )

        average_train_loss = (
            total_train_loss / len(train_dataset)
        )

        # Validation uses ordinary unweighted MSE.
        # This measures performance on the natural distribution.
        model.eval()

        with torch.no_grad():

            val_predictions = model(X_val_tensor)

            val_loss = nn.functional.mse_loss(
                val_predictions,
                y_val_tensor,
            ).item()

        if val_loss < best_val_loss:

            best_val_loss = val_loss

            best_state = {
                key: value.detach().clone()
                for key, value in model.state_dict().items()
            }

            patience_counter = 0

        else:
            patience_counter += 1

        if (epoch + 1) % 10 == 0:

            print(
                f"Epoch {epoch + 1:03d}/{EPOCHS} | "
                f"Train Loss: {average_train_loss:.6f} | "
                f"Val Loss: {val_loss:.6f}"
            )

        if patience_counter >= PATIENCE:

            print(
                f"\nEarly stopping at epoch {epoch + 1}"
            )

            break

    if best_state is None:
        raise RuntimeError(
            "Training did not produce a valid model."
        )

    model.load_state_dict(best_state)

    return best_val_loss


# --------------------------------------------------
# EVALUATION
# --------------------------------------------------

def evaluate_model(
    model,
    X_test,
    y_test,
    y_train,
):

    model.eval()

    X_tensor = torch.tensor(
        X_test,
        dtype=torch.float32
    )

    with torch.no_grad():

        predictions = (
            model(X_tensor)
            .numpy()
            .flatten()
        )

    # Regression metrics.
    mae = mean_absolute_error(
        y_test,
        predictions
    )

    rmse = float(
        np.sqrt(
            mean_squared_error(y_test, predictions)
        )
    )

    r2 = float(
        r2_score(y_test, predictions)
    )

    # Constant-mean regression baseline.
    baseline_predictions = np.full(
        len(y_test),
        np.mean(y_train),
        dtype=np.float32,
    )

    baseline_mae = mean_absolute_error(
        y_test,
        baseline_predictions
    )

    baseline_rmse = float(
        np.sqrt(
            mean_squared_error(
                y_test,
                baseline_predictions
            )
        )
    )

    # Round and clip predictions to known dataset range.
    rounded_predictions = np.clip(
        np.rint(predictions),
        np.min(y_train),
        np.max(y_train),
    )

    rounded_accuracy = np.mean(
        rounded_predictions == y_test
    )

    print("\nTEST RESULTS")
    print("-" * 45)

    print(f"MAE              : {mae:.4f}")
    print(f"RMSE             : {rmse:.4f}")
    print(f"R2               : {r2:.4f}")
    print(f"Rounded accuracy : {rounded_accuracy:.4f}")

    print("\nMEAN BASELINE")
    print("-" * 45)

    print(f"Baseline MAE     : {baseline_mae:.4f}")
    print(f"Baseline RMSE    : {baseline_rmse:.4f}")

    per_distance = {}

    print("\nPER-DISTANCE RESULTS")
    print("-" * 45)

    for distance in sorted(np.unique(y_test)):

        mask = y_test == distance

        distance_predictions = predictions[mask]

        distance_rounded = rounded_predictions[mask]

        distance_mae = mean_absolute_error(
            y_test[mask],
            distance_predictions,
        )

        distance_accuracy = np.mean(
            distance_rounded == y_test[mask]
        )

        count = int(np.sum(mask))

        per_distance[str(int(distance))] = {
            "samples": count,
            "mae": float(distance_mae),
            "rounded_accuracy": float(distance_accuracy),
        }

        print(
            f"Distance {int(distance)} | "
            f"Samples: {count} | "
            f"MAE: {distance_mae:.4f} | "
            f"Accuracy: {distance_accuracy:.4f}"
        )

    return {
        "mae": float(mae),
        "rmse": float(rmse),
        "r2": float(r2),
        "rounded_accuracy": float(rounded_accuracy),

        "mean_baseline": {
            "mae": float(baseline_mae),
            "rmse": float(baseline_rmse),
        },

        "per_distance": per_distance,
    }


# --------------------------------------------------
# SPLIT STATISTICS
# --------------------------------------------------

def print_split_distribution(name, y):

    counts = Counter(y.astype(int))

    print(f"\n{name} distribution:")

    for distance in sorted(counts):

        print(
            f"Distance {distance}: {counts[distance]}"
        )


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():

    set_seed()

    MODEL_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    print("Loading CubeMind AI dataset...")

    X, y = load_dataset()

    print(f"Dataset samples : {len(X)}")
    print(f"Input features  : {X.shape[1]}")

    print_split_distribution(
        "FULL DATASET",
        y
    )

    (
        X_train,
        X_val,
        X_test,
        y_train,
        y_val,
        y_test,
    ) = split_dataset(X, y)

    print("\nDATASET SPLIT")
    print("-" * 40)

    print(f"Training   : {len(X_train)}")
    print(f"Validation : {len(X_val)}")
    print(f"Testing    : {len(X_test)}")

    print_split_distribution(
        "TRAINING",
        y_train
    )

    print_split_distribution(
        "VALIDATION",
        y_val
    )

    print_split_distribution(
        "TESTING",
        y_test
    )

    # Fit scaler only on training data.
    scaler = StandardScaler()

    X_train = scaler.fit_transform(
        X_train
    ).astype(np.float32)

    X_val = scaler.transform(
        X_val
    ).astype(np.float32)

    X_test = scaler.transform(
        X_test
    ).astype(np.float32)

    class_weights = calculate_class_weights(
        y_train
    )

    print("\nInitializing neural network...")

    model = CubeDistanceMLP(
        input_size=INPUT_SIZE
    )

    parameters = sum(
        p.numel()
        for p in model.parameters()
    )

    print(f"Trainable parameters: {parameters}")

    print("\nStarting balanced training...")

    best_val_loss = train_model(
        model,
        X_train,
        y_train,
        X_val,
        y_val,
        class_weights,
    )

    results = evaluate_model(
        model,
        X_test,
        y_test,
        y_train,
    )

    # Preserve compatibility with mlp_predictor.py.
    torch.save(
        model.state_dict(),
        MODEL_PATH
    )

    joblib.dump(
        scaler,
        SCALER_PATH
    )

    report = {
        "model": "CubeDistanceMLP",
        "input_features": INPUT_SIZE,
        "architecture": [335, 256, 128, 1],
        "parameters": parameters,

        "dataset_samples": len(X),
        "training_samples": len(X_train),
        "validation_samples": len(X_val),
        "testing_samples": len(X_test),

        "best_validation_loss": float(best_val_loss),

        "training_strategy": {
            "loss": "weighted_mse",
            "class_weight_power": CLASS_WEIGHT_POWER,
            "class_weights": {
                str(key): float(value)
                for key, value in class_weights.items()
            },
            "split_strategy": (
                "stratified split for non-singleton classes; "
                "singleton classes retained in training"
            ),
        },

        "test_results": results,
        "random_seed": RANDOM_SEED,
    }

    with open(
        REPORT_PATH,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            report,
            file,
            indent=4
        )

    print("\nSAVED FILES")

    print(f"Model  : {MODEL_PATH}")
    print(f"Scaler : {SCALER_PATH}")
    print(f"Report : {REPORT_PATH}")

    print("\nNeural network training completed.")


if __name__ == "__main__":
    main()
