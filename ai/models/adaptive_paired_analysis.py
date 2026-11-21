
import csv
import json
import math
import random
from pathlib import Path

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score


PROJECT_ROOT = Path(__file__).resolve().parents[2]
RESULTS_DIR = PROJECT_ROOT / "data" / "ml" / "benchmark_results"

INPUT_CSV = RESULTS_DIR / "adaptive_selection_dataset_v2.csv"

OUTPUT_JSON = RESULTS_DIR / "adaptive_paired_analysis_report.json"
OUTPUT_CSV = RESULTS_DIR / "adaptive_paired_predictions.csv"

SEEDS = [42, 123, 2026]

V1_FEATURES = [
    "misplaced_stickers",
    "correct_stickers",
    "front_misplaced",
    "right_misplaced",
    "back_misplaced",
    "left_misplaced",
    "up_misplaced",
    "down_misplaced",
    "max_face_misplaced",
    "mean_face_misplaced",
    "std_face_misplaced",
]

V2_FEATURES = V1_FEATURES + [
    "misplaced_corners",
    "misplaced_edges",
    "corner_lower_bound",
    "edge_lower_bound",
    "corner_edge_ratio",
]

BOOTSTRAP_ITERATIONS = 10000
BOOTSTRAP_SEED = 20261114


def load_rows():
    with INPUT_CSV.open("r", newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    if len(rows) != 60:
        raise ValueError(
            f"Expected 60 samples, found {len(rows)}"
        )

    return rows


def make_xy(rows, feature_names):
    X = [
        [float(row[name]) for name in feature_names]
        for row in rows
    ]

    y = [
        1 if row["batch_faster"].strip().lower() == "true" else 0
        for row in rows
    ]

    return X, y


def make_random_forest():
    return RandomForestClassifier(
        n_estimators=300,
        max_depth=3,
        min_samples_leaf=4,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1,
    )


def evaluate_seed(rows, test_seed):
    train_rows = [
        row for row in rows
        if int(row["seed"]) != test_seed
    ]

    test_rows = [
        row for row in rows
        if int(row["seed"]) == test_seed
    ]

    if len(train_rows) != 40 or len(test_rows) != 20:
        raise ValueError(
            f"Invalid split for seed {test_seed}: "
            f"train={len(train_rows)}, test={len(test_rows)}"
        )

    X_train_v1, y_train = make_xy(train_rows, V1_FEATURES)
    X_test_v1, y_test = make_xy(test_rows, V1_FEATURES)

    X_train_v2, _ = make_xy(train_rows, V2_FEATURES)
    X_test_v2, _ = make_xy(test_rows, V2_FEATURES)

    model_v1 = make_random_forest()
    model_v2 = make_random_forest()

    model_v1.fit(X_train_v1, y_train)
    model_v2.fit(X_train_v2, y_train)

    predictions_v1 = model_v1.predict(X_test_v1).tolist()
    predictions_v2 = model_v2.predict(X_test_v2).tolist()

    records = []

    for row, actual, pred_v1, pred_v2 in zip(
        test_rows,
        y_test,
        predictions_v1,
        predictions_v2,
    ):
        correct_v1 = pred_v1 == actual
        correct_v2 = pred_v2 == actual

        if not correct_v1 and correct_v2:
            outcome = "v2_corrected"
        elif correct_v1 and not correct_v2:
            outcome = "v2_regressed"
        elif correct_v1 and correct_v2:
            outcome = "both_correct"
        else:
            outcome = "both_wrong"

        records.append({
            "seed": int(row["seed"]),
            "test_id": row["test_id"],
            "actual": actual,
            "v1_prediction": pred_v1,
            "v2_prediction": pred_v2,
            "v1_correct": correct_v1,
            "v2_correct": correct_v2,
            "outcome": outcome,
        })

    return records


def exact_mcnemar_test(corrected, regressed):
    discordant = corrected + regressed

    if discordant == 0:
        return {
            "discordant_pairs": 0,
            "exact_two_sided_p_value": 1.0,
        }

    smaller = min(corrected, regressed)

    lower_tail = sum(
        math.comb(discordant, k)
        for k in range(smaller + 1)
    ) / (2 ** discordant)

    p_value = min(1.0, 2.0 * lower_tail)

    return {
        "discordant_pairs": discordant,
        "exact_two_sided_p_value": p_value,
    }


def percentile(sorted_values, probability):
    position = (len(sorted_values) - 1) * probability

    lower_index = math.floor(position)
    upper_index = math.ceil(position)

    if lower_index == upper_index:
        return sorted_values[lower_index]

    fraction = position - lower_index

    return (
        sorted_values[lower_index] * (1 - fraction)
        + sorted_values[upper_index] * fraction
    )


def paired_bootstrap(differences):
    rng = random.Random(BOOTSTRAP_SEED)
    sample_count = len(differences)

    bootstrap_differences = []

    for _ in range(BOOTSTRAP_ITERATIONS):
        sampled = [
            differences[rng.randrange(sample_count)]
            for _ in range(sample_count)
        ]

        bootstrap_differences.append(
            sum(sampled) / sample_count
        )

    bootstrap_differences.sort()

    return {
        "iterations": BOOTSTRAP_ITERATIONS,
        "seed": BOOTSTRAP_SEED,
        "confidence_level": 0.95,
        "lower_95_percent": percentile(
            bootstrap_differences, 0.025
        ),
        "upper_95_percent": percentile(
            bootstrap_differences, 0.975
        ),
    }


def summarize(records):
    actual = [record["actual"] for record in records]

    predictions_v1 = [
        record["v1_prediction"] for record in records
    ]

    predictions_v2 = [
        record["v2_prediction"] for record in records
    ]

    correct_v1 = [
        record["v1_correct"] for record in records
    ]

    correct_v2 = [
        record["v2_correct"] for record in records
    ]

    corrected = sum(
        not v1 and v2
        for v1, v2 in zip(correct_v1, correct_v2)
    )

    regressed = sum(
        v1 and not v2
        for v1, v2 in zip(correct_v1, correct_v2)
    )

    differences = [
        int(v2) - int(v1)
        for v1, v2 in zip(correct_v1, correct_v2)
    ]

    return {
        "samples": len(records),
        "v1_accuracy": float(
            accuracy_score(actual, predictions_v1)
        ),
        "v2_accuracy": float(
            accuracy_score(actual, predictions_v2)
        ),
        "accuracy_difference": (
            sum(differences) / len(differences)
        ),
        "v1_correct_count": sum(correct_v1),
        "v2_correct_count": sum(correct_v2),
        "v2_corrected_cases": corrected,
        "v2_regressed_cases": regressed,
        "both_correct": sum(
            record["outcome"] == "both_correct"
            for record in records
        ),
        "both_wrong": sum(
            record["outcome"] == "both_wrong"
            for record in records
        ),
        "mcnemar_exact_test": exact_mcnemar_test(
            corrected, regressed
        ),
        "paired_bootstrap": paired_bootstrap(differences),
    }


def main():
    print("=" * 75)
    print("CUBEMIND AI - PAIRED ADAPTIVE SELECTOR ANALYSIS")
    print("=" * 75)

    rows = load_rows()
    all_records = []

    for seed in SEEDS:
        records = evaluate_seed(rows, seed)
        all_records.extend(records)

        seed_report = summarize(records)

        print(f"\nHELD-OUT SEED {seed}")
        print("-" * 60)
        print(
            f"V1 accuracy: "
            f"{seed_report['v1_accuracy']:.4f}"
        )
        print(
            f"V2 accuracy: "
            f"{seed_report['v2_accuracy']:.4f}"
        )
        print(
            f"Corrected by V2: "
            f"{seed_report['v2_corrected_cases']}"
        )
        print(
            f"Regressed in V2: "
            f"{seed_report['v2_regressed_cases']}"
        )

    overall = summarize(all_records)

    print("\n" + "=" * 75)
    print("OVERALL PAIRED RESULTS")
    print("=" * 75)

    print(f"Samples             : {overall['samples']}")
    print(f"V1 correct          : {overall['v1_correct_count']}")
    print(f"V2 correct          : {overall['v2_correct_count']}")
    print(f"V1 accuracy         : {overall['v1_accuracy']:.4f}")
    print(f"V2 accuracy         : {overall['v2_accuracy']:.4f}")
    print(
        f"Accuracy difference: "
        f"{overall['accuracy_difference']:+.4f}"
    )
    print(
        f"V2 corrected cases  : "
        f"{overall['v2_corrected_cases']}"
    )
    print(
        f"V2 regressed cases  : "
        f"{overall['v2_regressed_cases']}"
    )
    print(f"Both correct        : {overall['both_correct']}")
    print(f"Both wrong          : {overall['both_wrong']}")

    print("\nMCNEMAR EXACT TEST")
    print("-" * 60)
    print(
        "Discordant pairs    : "
        f"{overall['mcnemar_exact_test']['discordant_pairs']}"
    )
    print(
        "Exact p-value       : "
        f"{overall['mcnemar_exact_test']['exact_two_sided_p_value']:.6f}"
    )

    print("\nPAIRED BOOTSTRAP")
    print("-" * 60)
    print(
        "95% confidence interval: "
        f"[{overall['paired_bootstrap']['lower_95_percent']:.4f}, "
        f"{overall['paired_bootstrap']['upper_95_percent']:.4f}]"
    )

    seed_summaries = {}

    for seed in SEEDS:
        seed_records = [
            record for record in all_records
            if record["seed"] == seed
        ]
        seed_summaries[str(seed)] = summarize(seed_records)

    report = {
        "project": "CubeMind AI",
        "experiment": "Paired V1 versus V2 adaptive selector analysis",
        "samples": len(all_records),
        "models": {
            "type": "RandomForestClassifier",
            "estimators": 300,
            "max_depth": 3,
            "min_samples_leaf": 4,
            "class_weight": "balanced",
            "random_state": 42,
        },
        "evaluation": (
            "Leave-one-seed-out; identical held-out samples "
            "for V1 and V2"
        ),
        "per_seed": seed_summaries,
        "overall": overall,
        "interpretation_notes": [
            "McNemar's test compares paired correctness outcomes.",
            "The bootstrap interval resamples paired correctness differences.",
            "A non-significant p-value does not prove equivalence.",
            "The 60 samples are limited and results are exploratory.",
        ],
    }

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    with OUTPUT_JSON.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    with OUTPUT_CSV.open(
        "w", newline="", encoding="utf-8"
    ) as file:
        fieldnames = list(all_records[0].keys())
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_records)

    print("\nFILES SAVED")
    print(OUTPUT_JSON)
    print(OUTPUT_CSV)


if __name__ == "__main__":
    main()
