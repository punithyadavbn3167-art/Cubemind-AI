
import unittest

from simulator.cube import Cube
from ai.dataset.generator import state_to_key
from ai.features.feature_extractor import build_ml_feature_vector
from ai.models.mlp_predictor import CubeMLPPredictor


class TestMLPPredictor(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.predictor = CubeMLPPredictor()

    def test_solved_cube_features(self):
        cube = Cube()
        state = state_to_key(cube.get_state())

        features = build_ml_feature_vector(state)

        self.assertEqual(len(features), 335)
        self.assertEqual(sum(features[:324]), 54)

    def test_solved_cube_prediction_is_finite(self):
        cube = Cube()
        state = state_to_key(cube.get_state())

        result = self.predictor.predict(state)

        self.assertTrue(
            isinstance(result["estimated_distance"], float)
        )

        self.assertTrue(
            abs(result["estimated_distance"]) < float("inf")
        )

    def test_one_move_prediction_is_finite(self):
        cube = Cube()
        cube.move("R")

        state = state_to_key(cube.get_state())
        result = self.predictor.predict(state)

        self.assertTrue(
            abs(result["estimated_distance"]) < float("inf")
        )


if __name__ == "__main__":
    unittest.main()
