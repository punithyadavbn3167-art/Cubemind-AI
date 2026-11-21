
import csv
import random
from pathlib import Path

from simulator.cube import Cube
from solver.moves import VALID_MOVES
from solver.solver import IDAStarSolver

from ai.dataset.generator import state_to_key


OUTPUT_PATH = Path("data/ml/datasets/generalization_dataset.csv")

TARGET_SAMPLES = 20
SCRAMBLE_LENGTHS = (4, 5, 6)
RANDOM_SEED = 42
MAX_ATTEMPTS = 100


def generate_scramble(length):
    """Generate a random sequence without consecutive turns of the same face."""
    scramble = []
    previous_face = None

    while len(scramble) < length:
        move = random.choice(VALID_MOVES)
        face = move[0]

        if face == previous_face:
            continue

        scramble.append(move)
        previous_face = face

    return scramble


def generate_generalization_dataset():
    random.seed(RANDOM_SEED)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    solver = IDAStarSolver(max_depth=10)

    records = []
    seen_states = set()

    solved_count = 0
    timeout_count = 0
    attempts = 0

    print("CUBEMIND AI - GENERALIZATION DATASET")
    print("=" * 50)

    while len(records) < TARGET_SAMPLES and attempts < MAX_ATTEMPTS:
        attempts += 1

        scramble_length = random.choice(SCRAMBLE_LENGTHS)
        scramble = generate_scramble(scramble_length)

        cube = Cube()
        cube.execute_sequence(" ".join(scramble))

        state = state_to_key(cube.get_state())

        if state in seen_states:
            continue

        seen_states.add(state)

        result = solver.solve(cube)

        if not result.solved:
            timeout_count += 1
            print(
                f"Attempt {attempts}: TIMEOUT "
                f"(scramble length {scramble_length})"
            )
            continue

        exact_distance = len(result.moves)

        records.append({
            "state": state,
            "distance": exact_distance,
            "label_type": "exact_idastar",
            "scramble_length": scramble_length
        })

        solved_count += 1

        print(
            f"Sample {len(records):02d}/{TARGET_SAMPLES} | "
            f"Scramble: {scramble_length} | "
            f"Exact distance: {exact_distance}"
        )

    with OUTPUT_PATH.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "state",
                "distance",
                "label_type",
                "scramble_length"
            ]
        )
        writer.writeheader()
        writer.writerows(records)

    print("\nDATASET SUMMARY")
    print("=" * 50)
    print(f"Attempts       : {attempts}")
    print(f"Successful     : {solved_count}")
    print(f"Timeouts       : {timeout_count}")
    print(f"Unique states  : {len(records)}")
    print(f"Saved to       : {OUTPUT_PATH.resolve()}")

    if records:
        print("\nEXACT DISTANCE DISTRIBUTION")
        for distance in sorted(set(r["distance"] for r in records)):
            count = sum(
                r["distance"] == distance for r in records
            )
            print(f"Distance {distance}: {count}")


if __name__ == "__main__":
    generate_generalization_dataset()
