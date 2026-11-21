
from pathlib import Path

import joblib
import numpy as np
import torch

from ai.models.mlp_model import CubeDistanceMLP
from ai.features.feature_extractor import build_ml_feature_vector
from ai.features.sticker_encoder import validate_state


PROJECT_ROOT = Path(__file__).resolve().parents[2]

MODEL_PATH = PROJECT_ROOT / "data/ml/models/cube_distance_mlp.pth"
SCALER_PATH = PROJECT_ROOT / "data/ml/models/mlp_scaler.joblib"


class CubeMLPPredictor:

    def __init__(self, model_path=MODEL_PATH, scaler_path=SCALER_PATH):

        self.device = torch.device("cpu")

        if not Path(model_path).exists():
            raise FileNotFoundError(f"Model not found: {model_path}")

        if not Path(scaler_path).exists():
            raise FileNotFoundError(f"Scaler not found: {scaler_path}")

        self.model = CubeDistanceMLP(input_size=335)

        state_dict = torch.load(
            model_path,
            map_location=self.device,
            weights_only=True
        )

        self.model.load_state_dict(state_dict)
        self.model.to(self.device)
        self.model.eval()

        self.scaler = joblib.load(scaler_path)

    def predict_many(self, states):

        if not states:
            return []

        feature_matrix = []

        for state in states:

            validate_state(state)

            features = build_ml_feature_vector(state)

            if len(features) != 335:
                raise ValueError("Expected 335 features.")

            feature_matrix.append(features)

        feature_array = np.asarray(
            feature_matrix,
            dtype=np.float32
        )

        scaled_features = self.scaler.transform(feature_array)

        tensor = torch.tensor(
            scaled_features,
            dtype=torch.float32,
            device=self.device
        )

        with torch.no_grad():
            predictions = self.model(tensor)

        values = predictions.cpu().numpy().reshape(-1)

        return [
            {
                "estimated_distance": float(value),
                "rounded_distance": max(
                    0, int(np.rint(value))
                )
            }
            for value in values
        ]

    def predict(self, state):

        return self.predict_many([state])[0]
