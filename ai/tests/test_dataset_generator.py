
# ============================================================
# CubeMind AI
# Part 07.1 - Dataset Generator Tests
# ============================================================

import tempfile
import unittest

from pathlib import Path

from simulator.cube import Cube
from ai.dataset.generator import (
    state_to_key,
    key_to_state,
    generate_exact_distance_dataset
)


class TestDatasetGenerator(unittest.TestCase):

    # --------------------------------------------------------
    # TEST 1: Solved state encoding
    # --------------------------------------------------------

    def test_solved_state_encoding(self):

        cube = Cube()

        key = state_to_key(
            cube.get_state()
        )

        self.assertEqual(len(key), 54)

    # --------------------------------------------------------
    # TEST 2: Encoding round trip
    # --------------------------------------------------------

    def test_encoding_round_trip(self):

        cube = Cube()

        original = cube.get_state()

        key = state_to_key(original)

        restored = key_to_state(key)

        self.assertEqual(original, restored)

    # --------------------------------------------------------
    # TEST 3: Invalid key length
    # --------------------------------------------------------

    def test_invalid_key(self):

        with self.assertRaises(ValueError):

            key_to_state("ABC")

    # --------------------------------------------------------
    # TEST 4: Depth zero
    # --------------------------------------------------------

    def test_depth_zero(self):

        records = generate_exact_distance_dataset(
            max_depth=0,
            output_path=None
        )

        self.assertEqual(len(records), 1)

        self.assertEqual(
            records[0]["distance"],
            0
        )

    # --------------------------------------------------------
    # TEST 5: Depth one
    # --------------------------------------------------------

    def test_depth_one(self):

        records = generate_exact_distance_dataset(
            max_depth=1,
            output_path=None
        )

        self.assertEqual(len(records), 19)

        distances = [
            record["distance"]
            for record in records
        ]

        self.assertEqual(
            distances.count(0),
            1
        )

        self.assertEqual(
            distances.count(1),
            18
        )

    # --------------------------------------------------------
    # TEST 6: No duplicate states
    # --------------------------------------------------------

    def test_duplicate_removal(self):

        records = generate_exact_distance_dataset(
            max_depth=2,
            output_path=None
        )

        states = [
            record["state"]
            for record in records
        ]

        self.assertEqual(
            len(states),
            len(set(states))
        )

    # --------------------------------------------------------
    # TEST 7: All labels are exact BFS labels
    # --------------------------------------------------------

    def test_label_type(self):

        records = generate_exact_distance_dataset(
            max_depth=2,
            output_path=None
        )

        for record in records:

            self.assertEqual(
                record["label_type"],
                "exact_bfs"
            )

    # --------------------------------------------------------
    # TEST 8: Correct state length
    # --------------------------------------------------------

    def test_state_length(self):

        records = generate_exact_distance_dataset(
            max_depth=2,
            output_path=None
        )

        for record in records:

            self.assertEqual(
                len(record["state"]),
                54
            )

    # --------------------------------------------------------
    # TEST 9: CSV export
    # --------------------------------------------------------

    def test_csv_export(self):

        with tempfile.TemporaryDirectory() as folder:

            output = (
                Path(folder)
                / "dataset.csv"
            )

            records = generate_exact_distance_dataset(
                max_depth=1,
                output_path=output
            )

            self.assertTrue(output.exists())

            self.assertEqual(
                len(records),
                19
            )

    # --------------------------------------------------------
    # TEST 10: Invalid depth
    # --------------------------------------------------------

    def test_invalid_depth(self):

        with self.assertRaises(ValueError):

            generate_exact_distance_dataset(
                max_depth=-1,
                output_path=None
            )


if __name__ == "__main__":

    unittest.main()
