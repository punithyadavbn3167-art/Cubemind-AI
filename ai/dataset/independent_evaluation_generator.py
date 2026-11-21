
import csv
import random
from collections import Counter
from pathlib import Path

from simulator.cube import Cube, FACE_NAMES
from solver.moves import VALID_MOVES
from solver.solver import IDAStarSolver


ROOT = Path(__file__).resolve().parents[2]

DATASET_DIR = ROOT / "data" / "ml" / "datasets"

SOURCE_FILES = [
    DATASET_DIR / "exact_distance_dataset.csv",
    DATASET_DIR / "expanded_training_dataset.csv",
    DATASET_DIR / "generalization_dataset.csv",
]

OUTPUT_FILE = DATASET_DIR / "independent_evaluation_dataset.csv"

TARGET_STATES = 100
MAX_ATTEMPTS = 2000
MIN_SCRAMBLE_LENGTH = 4
MAX_SCRAMBLE_LENGTH = 7
MIN_EXACT_DISTANCE = 4
MAX_EXACT_DISTANCE = 7
RANDOM_SEED = 2026


def state_to_key(state):
    """Convert the six-face cube state into a 54-character key."""
    return "".join(
        "".join(state[face])
        for face in FACE_NAMES
    )


def load_existing_states():
    """Load states that must not appear in the new evaluation set."""
    existing_states = set()

    for file_path in SOURCE_FILES:
        if not file_path.exists():
            raise FileNotFoundError(
                f"Required dataset not found: {file_path}"
            )

        with file_path.open("r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)

            for row in reader:
                existing_states.add(row["state"])

    return existing_states


def normalize_moves(moves):
    """Normalize solver output into a list of move notations."""
    if moves is None:
        return []

    if isinstance(moves, str):
        return moves.split()

    return list(moves)


def generate_scramble(rng):
    """Generate a random scramble of length 4–7."""
    length = rng.randint(
        MIN_SCRAMBLE_LENGTH,
        MAX_SCRAMBLE_LENGTH
    )

    return [
        rng.choice(VALID_MOVES)
        for _ in range(length)
    ]


def verify_solution(scramble, solution):
    """Replay the scramble and solution independently."""
    verification_cube = Cube()

    verification_cube.execute_sequence(" ".join(scramble))

    verification_cube.execute_sequence(" ".join(solution))

    return verification_cube.is_solved()


def generate_dataset():
    print("CUBEMIND AI - INDEPENDENT EVALUATION DATASET")
    print("=" * 65)

    rng = random.Random(RANDOM_SEED)

    existing_states = load_existing_states()

    print(f"Existing states excluded: {len(existing_states)}")
    print(f"Target evaluation states : {TARGET_STATES}")
    print(
        f"Scramble lengths        : "
        f"{MIN_SCRAMBLE_LENGTH}-{MAX_SCRAMBLE_LENGTH}"
    )
    print(
        f"Accepted exact distances: "
        f"{MIN_EXACT_DISTANCE}-{MAX_EXACT_DISTANCE}"
    )

    print("\nInitializing IDA* solver...")

    solver = IDAStarSolver(max_depth=10)

    print("\nGenerating independent evaluation states...")
    print("-" * 65)

    records = []
    generated_states = set()

    attempts = 0
    timeouts = 0
    invalid_solutions = 0
    rejected_distances = 0
    duplicates = 0

    while len(records) < TARGET_STATES and attempts < MAX_ATTEMPTS:
        attempts += 1

        scramble = generate_scramble(rng)

        cube = Cube()
        cube.execute_sequence(" ".join(scramble))

        state = state_to_key(cube.get_state())

        if state in existing_states or state in generated_states:
            duplicates += 1
            continue

        result = solver.solve(cube)

        if not result.solved:
            timeouts += 1
            continue

        solution = normalize_moves(result.moves)
        exact_distance = len(solution)

        # Verify that the returned solution really solves the scramble.
        if not verify_solution(scramble, solution):
            invalid_solutions += 1
            continue

        # Keep only states in the intended evaluation range.
        if not (
            MIN_EXACT_DISTANCE
            <= exact_distance
            <= MAX_EXACT_DISTANCE
        ):
            rejected_distances += 1
            continue

        generated_states.add(state)

        records.append({
            "state": state,
            "distance": exact_distance,
            "label_type": "independent_verified_idastar",
            "scramble_length": len(scramble),
        })

        print(
            f"State {len(records):03d}/{TARGET_STATES} | "
            f"Scramble: {len(scramble)} | "
            f"Exact distance: {exact_distance} | "
            f"Verified: YES"
        )

    if not records:
        raise RuntimeError(
            "No evaluation states were generated. "
            "Check solver behavior and dataset paths."
        )

    DATASET_DIR.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:
        fieldnames = [
            "state",
            "distance",
            "label_type",
            "scramble_length",
        ]

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(records)

    distribution = Counter(
        record["distance"]
        for record in records
    )

    print("\n" + "=" * 65)
    print("INDEPENDENT EVALUATION DATASET SUMMARY")
    print("=" * 65)

    print(f"Attempts          : {attempts}")
    print(f"Generated         : {len(records)}")
    print(f"Timeouts          : {timeouts}")
    print(f"Invalid solutions : {invalid_solutions}")
    print(f"Rejected distances: {rejected_distances}")
    print(f"Duplicates        : {duplicates}")
    print(f"Unique states     : {len(generated_states)}")

    print("\nEXACT DISTANCE DISTRIBUTION")

    for distance in sorted(distribution):
        print(
            f"Distance {distance}: "
            f"{distribution[distance]}"
        )

    print(f"\nSaved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    generate_dataset()
