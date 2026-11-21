
import csv
import random
from pathlib import Path

from simulator.cube import Cube
from solver.moves import VALID_MOVES
from solver.solver import IDAStarSolver

from ai.dataset.generator import state_to_key


OUTPUT_PATH = Path(
    "data/ml/datasets/expanded_training_dataset.csv"
)

BFS_PATH = Path(
    "data/ml/datasets/exact_distance_dataset.csv"
)

HELDOUT_PATH = Path(
    "data/ml/datasets/generalization_dataset.csv"
)

TARGET_SAMPLES = 300
SCRAMBLE_LENGTHS = (4, 5, 6)
RANDOM_SEED = 123
MAX_ATTEMPTS = 1500


def load_existing_states(path):
    states = set()

    if not path.exists():
        return states

    with path.open("r", newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            states.add(row["state"])

    return states


def generate_scramble(length):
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


def verify_solution(scramble, solution):
    """Apply scramble and solution to a fresh cube."""
    verification_cube = Cube()

    verification_cube.execute_sequence(" ".join(scramble))

    if solution:
        verification_cube.execute_sequence(" ".join(solution))

    return verification_cube.is_solved()


def generate_dataset():
    random.seed(RANDOM_SEED)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    seen_states = load_existing_states(BFS_PATH)
    heldout_states = load_existing_states(HELDOUT_PATH)

    seen_states.update(heldout_states)

    solver = IDAStarSolver(max_depth=10)

    records = []
    attempts = 0
    timeouts = 0
    invalid_solutions = 0

    print("CUBEMIND AI - EXPANDED TRAINING DATASET")
    print("=" * 55)
    print(f"Existing states excluded: {len(seen_states)}")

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
            timeouts += 1
            continue

        solution = result.moves
        exact_distance = len(solution)

        if not verify_solution(scramble, solution):
            invalid_solutions += 1
            print(f"Rejected invalid solution at attempt {attempts}")
            continue

        records.append({
            "state": state,
            "distance": exact_distance,
            "label_type": "verified_idastar",
            "scramble_length": scramble_length
        })

        print(
            f"Sample {len(records):03d}/{TARGET_SAMPLES} | "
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
    print("=" * 55)
    print(f"Attempts          : {attempts}")
    print(f"Generated         : {len(records)}")
    print(f"Timeouts          : {timeouts}")
    print(f"Invalid solutions : {invalid_solutions}")
    print(f"Saved to          : {OUTPUT_PATH.resolve()}")

    print("\nEXACT DISTANCE DISTRIBUTION")

    for distance in sorted(set(r["distance"] for r in records)):
        count = sum(
            r["distance"] == distance for r in records
        )
        print(f"Distance {distance}: {count}")

    if len(records) < TARGET_SAMPLES:
        print("\nWARNING: Target sample count was not reached.")


if __name__ == "__main__":
    generate_dataset()
