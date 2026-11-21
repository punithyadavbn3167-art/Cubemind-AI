
# CubeMind AI - Part 07.3 Tests
# Feature Engineering Validation

import unittest

from simulator.cube import Cube
from ai.dataset.generator import state_to_key

from ai.features.feature_extractor import (
    extract_features,
    features_to_vector,
    build_ml_feature_vector,
    FEATURE_NAMES,
    ENGINEERED_FEATURE_COUNT,
    ML_FEATURE_COUNT,
)


class TestFeatureExtractor(unittest.TestCase):

    def setUp(self):
        self.cube = Cube()
        self.solved_state = state_to_key(
            self.cube.get_state()
        )

    def test_solved_cube_has_zero_misplaced(self):
        features = extract_features(self.solved_state)

        self.assertEqual(
            features["misplaced_stickers"], 0
        )
        self.assertEqual(
            features["correct_stickers"], 54
        )

    def test_solved_cube_has_zero_face_mismatches(self):
        features = extract_features(self.solved_state)

        for name in FEATURE_NAMES[2:8]:
            self.assertEqual(features[name], 0)

    def test_solved_cube_has_zero_standard_deviation(self):
        features = extract_features(self.solved_state)

        self.assertEqual(
            features["std_face_misplaced"], 0.0
        )

    def test_one_move_changes_sticker_features(self):
        self.cube.move("R")

        state = state_to_key(self.cube.get_state())
        features = extract_features(state)

        self.assertGreater(
            features["misplaced_stickers"], 0
        )
        self.assertLess(
            features["correct_stickers"], 54
        )

    def test_correct_plus_misplaced_equals_54(self):
        self.cube.execute_sequence("R U F")

        state = state_to_key(self.cube.get_state())
        features = extract_features(state)

        self.assertEqual(
            features["correct_stickers"]
            + features["misplaced_stickers"],
            54
        )

    def test_face_mismatches_sum_to_total(self):
        self.cube.execute_sequence("R U F")

        state = state_to_key(self.cube.get_state())
        features = extract_features(state)

        face_total = sum(
            features[name]
            for name in FEATURE_NAMES[2:8]
        )

        self.assertEqual(
            face_total,
            features["misplaced_stickers"]
        )

    def test_feature_vector_length(self):
        features = extract_features(self.solved_state)

        vector = features_to_vector(features)

        self.assertEqual(
            len(vector),
            ENGINEERED_FEATURE_COUNT
        )

    def test_combined_ml_vector_length(self):
        vector = build_ml_feature_vector(
            self.solved_state
        )

        self.assertEqual(len(vector), ML_FEATURE_COUNT)
        self.assertEqual(len(vector), 335)

    def test_invalid_state_length(self):
        with self.assertRaises(ValueError):
            extract_features("FRBLUD")

    def test_invalid_color(self):
        invalid = "X" + self.solved_state[1:]

        with self.assertRaises(ValueError):
            extract_features(invalid)

    def test_missing_feature_rejected(self):
        features = extract_features(self.solved_state)

        del features["front_misplaced"]

        with self.assertRaises(ValueError):
            features_to_vector(features)


if __name__ == "__main__":
    unittest.main()
