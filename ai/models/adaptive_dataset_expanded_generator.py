
# ============================================================
# CubeMind AI
# Part 07.13.5.8 - Expanded Adaptive Dataset Generator
# Stage 1: State Generation + Feature Extraction
# ============================================================

import csv
import random
import json

from pathlib import Path
from datetime import datetime

from simulator.cube import Cube
from solver.moves import VALID_MOVES

from ai.features.feature_extractor import (
    extract_features,
    FEATURE_NAMES
)

from ai.features.adaptive_feature_extractor import (
    extract_adaptive_features
)


# ============================================================
# CONFIGURATION
# ============================================================

SEED = 20261117

# Keep True for pilot generation.
# Change to False only when ready for full generation.
PILOT_MODE = False

PILOT_STATES_PER_GROUP = 3
FULL_STATES_PER_GROUP = 100

DIFFICULTY_GROUPS = {
    "A": (3, 4),
    "B": (5, 6),
    "C": (7, 8),
    "D": (9, 10),
}

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RESULTS_DIR = (
    PROJECT_ROOT
    / "data"
    / "ml"
    / "benchmark_results"
)

V1_DATASET = (
    RESULTS_DIR
    / "adaptive_selection_dataset.csv"
)

V2_DATASET = (
    RESULTS_DIR
    / "adaptive_selection_dataset_v2.csv"
)


# ============================================================
# MODE-DEPENDENT OUTPUT PATHS
# ============================================================

DATASET_SUFFIX = "pilot" if PILOT_MODE else "full"

OUTPUT_CSV = (
    RESULTS_DIR
    / f"adaptive_selection_dataset_expanded_{DATASET_SUFFIX}.csv"
)

OUTPUT_JSON = (
    RESULTS_DIR
    / f"adaptive_selection_dataset_expanded_{DATASET_SUFFIX}.json"
)


# ============================================================
# STATE REPRESENTATION
# ============================================================

FACE_ORDER = (
    "front",
    "right",
    "back",
    "left",
    "up",
    "down"
)


def get_state_key(cube):

    state = cube.get_state()

    return "".join(
        sticker
        for face in FACE_ORDER
        for sticker in state[face]
    )


# ============================================================
# LOAD EXISTING STATES
# ============================================================

def load_existing_states():

    existing_states = set()

    for dataset_path in (V1_DATASET, V2_DATASET):

        if not dataset_path.exists():

            print(
                "WARNING: Existing dataset not found:",
                dataset_path.name
            )

            continue

        with open(
            dataset_path,
            "r",
            newline="",
            encoding="utf-8"
        ) as file:

            reader = csv.DictReader(file)

            if "state" not in (reader.fieldnames or []):

                raise ValueError(
                    f"Missing state column in {dataset_path.name}"
                )

            for row in reader:

                state = row["state"]

                if len(state) == 54:

                    existing_states.add(state)

    return existing_states


# ============================================================
# GENERATE ONE SCRAMBLE
# ============================================================

def generate_scramble(rng, minimum, maximum):

    length = rng.randint(minimum, maximum)

    moves = []

    previous_face = None

    while len(moves) < length:

        move = rng.choice(VALID_MOVES)

        if move[0] == previous_face:
            continue

        moves.append(move)

        previous_face = move[0]

    return " ".join(moves)


# ============================================================
# EXTRACT ALL 16 FEATURES
# ============================================================

def extract_all_features(cube):

    state_key = get_state_key(cube)

    sticker_features = extract_features(state_key)

    cubie_features = extract_adaptive_features(cube)

    features = {
        **sticker_features,
        **cubie_features
    }

    if len(features) != 16:

        raise RuntimeError(
            f"Expected 16 features, received {len(features)}"
        )

    return features


# ============================================================
# GENERATE UNIQUE DATASET
# ============================================================

def generate_dataset():

    rng = random.Random(SEED)

    seen_states = load_existing_states()

    original_existing_count = len(seen_states)

    samples = []

    states_per_group = (
        PILOT_STATES_PER_GROUP
        if PILOT_MODE
        else FULL_STATES_PER_GROUP
    )

    print("=" * 65)
    print("CUBEMIND AI - EXPANDED ADAPTIVE DATASET GENERATOR")
    print("=" * 65)

    print("Random seed:", SEED)
    print("Pilot mode:", PILOT_MODE)
    print("Dataset suffix:", DATASET_SUFFIX)
    print("Existing unique states:", original_existing_count)

    for group_name, (minimum, maximum) in DIFFICULTY_GROUPS.items():

        generated = 0

        attempts = 0

        max_attempts = states_per_group * 500

        print()

        print(
            f"GROUP {group_name}: "
            f"scramble length {minimum}-{maximum}"
        )

        while generated < states_per_group:

            attempts += 1

            if attempts > max_attempts:

                raise RuntimeError(
                    f"Could not generate enough unique states "
                    f"for group {group_name}"
                )

            scramble = generate_scramble(
                rng,
                minimum,
                maximum
            )

            cube = Cube()

            cube.execute_sequence(scramble)

            state_key = get_state_key(cube)

            if state_key in seen_states:
                continue

            seen_states.add(state_key)

            features = extract_all_features(cube)

            sample = {
                "sample_id": len(samples) + 1,
                "group": group_name,
                "scramble_length": len(scramble.split()),
                "scramble": scramble,
                "state": state_key,
                **features
            }

            samples.append(sample)

            generated += 1

            print(
                f"Generated {generated}/{states_per_group} "
                f"| State ID: {sample['sample_id']} "
                f"| Features: {len(features)}"
            )

    return samples


# ============================================================
# SAVE DATASET
# ============================================================

def save_dataset(samples):

    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    if not samples:

        raise ValueError("No samples generated.")

    fieldnames = list(samples[0].keys())

    # Save CSV
    with open(
        OUTPUT_CSV,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()

        writer.writerows(samples)

    # Save JSON report
    report = {
        "project": "CubeMind AI",
        "part": "07.13.5.8",
        "stage": "state_generation_and_feature_extraction",
        "created_at": datetime.now().isoformat(),
        "seed": SEED,
        "pilot_mode": PILOT_MODE,
        "dataset_suffix": DATASET_SUFFIX,
        "total_samples": len(samples),
        "feature_count": 16,
        "feature_names": (
            list(FEATURE_NAMES)
            + [
                "misplaced_corners",
                "misplaced_edges",
                "corner_lower_bound",
                "edge_lower_bound",
                "corner_edge_ratio"
            ]
        ),
        "difficulty_groups": DIFFICULTY_GROUPS,
        "samples": samples
    }

    with open(
        OUTPUT_JSON,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            report,
            file,
            indent=4
        )

    print()

    print(f"{DATASET_SUFFIX.upper()} DATASET SAVED")

    print("CSV:", OUTPUT_CSV)

    print("JSON:", OUTPUT_JSON)


# ============================================================
# GENERATION SUMMARY
# ============================================================

def print_summary(samples):

    print()

    print("=" * 65)
    print("GENERATION SUMMARY")
    print("=" * 65)

    print("Dataset mode:", DATASET_SUFFIX.upper())

    print("Total generated:", len(samples))

    print(
        "Unique states:",
        len({sample["state"] for sample in samples})
    )

    print("Features per state:", 16)

    for group_name in DIFFICULTY_GROUPS:

        count = sum(
            sample["group"] == group_name
            for sample in samples
        )

        print(f"Group {group_name}: {count}")

    print()

    print("CSV output:", OUTPUT_CSV.name)

    print("JSON output:", OUTPUT_JSON.name)

    print()

    print(
        f"Next stage: validate {DATASET_SUFFIX} "
        "states and feature values."
    )


# ============================================================
# MAIN
# ============================================================

def main():

    samples = generate_dataset()

    save_dataset(samples)

    print_summary(samples)


if __name__ == "__main__":

    main()
