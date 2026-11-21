
# ============================================================
# CubeMind AI
# Part 07.1 - Exact Dataset Generator
# ============================================================

import csv
from collections import deque
from pathlib import Path

from simulator.cube import Cube, FACE_NAMES
from solver.moves import VALID_MOVES


# ============================================================
# CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DEFAULT_OUTPUT = (
    PROJECT_ROOT
    / "data"
    / "ml"
    / "datasets"
    / "exact_distance_dataset.csv"
)


# ============================================================
# STATE ENCODING
# ============================================================

def state_to_key(state):
    """
    Convert a cube state dictionary into a
    deterministic 54-character string.
    """

    if not isinstance(state, dict):
        raise TypeError("Cube state must be a dictionary.")

    key = []

    for face in FACE_NAMES:

        if face not in state:
            raise ValueError(f"Missing face: {face}")

        if len(state[face]) != 9:
            raise ValueError(
                f"{face} must contain exactly 9 stickers."
            )

        key.extend(state[face])

    return "".join(key)


def key_to_state(key):
    """
    Convert a 54-character state key back
    into the simulator's state dictionary.
    """

    if not isinstance(key, str):
        raise TypeError("State key must be a string.")

    if len(key) != 54:
        raise ValueError(
            "State key must contain exactly 54 stickers."
        )

    state = {}

    for index, face in enumerate(FACE_NAMES):

        start = index * 9
        end = start + 9

        state[face] = list(key[start:end])

    return state


# ============================================================
# DATASET GENERATION
# ============================================================

def generate_exact_distance_dataset(
    max_depth=3,
    output_path=DEFAULT_OUTPUT
):
    """
    Generate all states reachable within max_depth
    and assign their exact shortest distances.

    BFS guarantees shortest distances within the
    explored region.
    """

    if not isinstance(max_depth, int) or isinstance(
        max_depth, bool
    ):
        raise TypeError("max_depth must be an integer.")

    if max_depth < 0:
        raise ValueError(
            "max_depth cannot be negative."
        )

    # --------------------------------------------------------
    # INITIAL SOLVED STATE
    # --------------------------------------------------------

    solved_cube = Cube()

    solved_key = state_to_key(
        solved_cube.get_state()
    )

    # Maps state -> shortest known distance.
    distances = {
        solved_key: 0
    }

    # BFS queue.
    queue = deque([
        solved_key
    ])

    # --------------------------------------------------------
    # BREADTH-FIRST SEARCH
    # --------------------------------------------------------

    while queue:

        current_key = queue.popleft()

        current_depth = distances[current_key]

        # Do not expand states beyond the requested depth.
        if current_depth >= max_depth:
            continue

        # Restore the current state in a simulator cube.
        current_cube = Cube()

        current_cube.set_state(
            key_to_state(current_key)
        )

        # Explore all 18 legal moves.
        for move in VALID_MOVES:

            next_cube = Cube()

            next_cube.set_state(
                current_cube.get_state()
            )

            next_cube.move(move)

            next_key = state_to_key(
                next_cube.get_state()
            )

            # Visited-state check.
            if next_key in distances:
                continue

            next_depth = current_depth + 1

            distances[next_key] = next_depth

            queue.append(next_key)

    # --------------------------------------------------------
    # CONVERT TO DATASET RECORDS
    # --------------------------------------------------------

    records = [
        {
            "state": state,
            "distance": distance,
            "label_type": "exact_bfs"
        }
        for state, distance in distances.items()
    ]

    records.sort(
        key=lambda record: (
            record["distance"],
            record["state"]
        )
    )

    # --------------------------------------------------------
    # SAVE CSV
    # --------------------------------------------------------

    if output_path is not None:

        output_path = Path(output_path)

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with open(
            output_path,
            "w",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=[
                    "state",
                    "distance",
                    "label_type"
                ]
            )

            writer.writeheader()
            writer.writerows(records)

    return records


# ============================================================
# DATASET STATISTICS
# ============================================================

def print_dataset_statistics(records):

    if not records:
        print("Dataset is empty.")
        return

    print("\n========== CUBEMIND AI DATASET ==========")

    print("Total states:", len(records))

    print("\nDistance distribution:")

    distribution = {}

    for record in records:

        distance = record["distance"]

        distribution[distance] = (
            distribution.get(distance, 0) + 1
        )

    for depth in sorted(distribution):

        print(
            f"Distance {depth}: "
            f"{distribution[depth]} states"
        )

    print("==========================================")


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    MAX_DEPTH = 3

    print("Generating CubeMind AI training dataset...")

    records = generate_exact_distance_dataset(
        max_depth=MAX_DEPTH
    )

    print_dataset_statistics(records)

    print("\nDataset saved to:")

    print(DEFAULT_OUTPUT)
