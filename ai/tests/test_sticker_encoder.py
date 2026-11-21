
# CubeMind AI - Part 07.2 Tests

import unittest

from simulator.cube import Cube
from ai.dataset.generator import state_to_key
from ai.features.sticker_encoder import (
    encode_state,
    decode_features,
    validate_state,
    encode_records,
    FEATURE_COUNT,
)


class TestStickerEncoder(unittest.TestCase):

    def setUp(self):
        cube = Cube()
        self.state = state_to_key(cube.get_state())

    def test_feature_count(self):
        features = encode_state(self.state)
        self.assertEqual(len(features), 324)

    def test_binary_values(self):
        features = encode_state(self.state)
        self.assertTrue(all(x in (0, 1) for x in features))

    def test_one_hot_per_sticker(self):
        features = encode_state(self.state)

        for i in range(0, FEATURE_COUNT, 6):
            block = features[i:i + 6]
            self.assertEqual(sum(block), 1)

    def test_encode_decode_round_trip(self):
        features = encode_state(self.state)
        decoded = decode_features(features)
        self.assertEqual(decoded, self.state)

    def test_unknown_color(self):
        invalid = "X" + self.state[1:]

        with self.assertRaises(ValueError):
            encode_state(invalid)

    def test_invalid_state_length(self):
        with self.assertRaises(ValueError):
            encode_state("FRBLUD")

    def test_invalid_color_count(self):
        invalid = "F" * 10 + self.state[10:]

        with self.assertRaises(ValueError):
            validate_state(invalid)

    def test_invalid_feature_length(self):
        with self.assertRaises(ValueError):
            decode_features([0] * 300)

    def test_invalid_one_hot_block(self):
        features = encode_state(self.state)
        features[0:6] = [0, 0, 0, 0, 0, 0]

        with self.assertRaises(ValueError):
            decode_features(features)

    def test_encode_dataset_records(self):
        records = [{
            "state": self.state,
            "distance": 0,
            "label_type": "exact_bfs"
        }]

        encoded = encode_records(records)

        self.assertEqual(len(encoded), 1)
        self.assertEqual(len(encoded[0]["features"]), 324)
        self.assertEqual(encoded[0]["distance"], 0)
        self.assertEqual(encoded[0]["label_type"], "exact_bfs")


if __name__ == "__main__":
    unittest.main()
