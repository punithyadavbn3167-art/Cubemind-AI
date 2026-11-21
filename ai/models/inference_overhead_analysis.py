
import csv
import json
import statistics
from collections import defaultdict
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RESULTS_DIR = PROJECT_ROOT / "data" / "ml" / "benchmark_results"

SEEDS = [42, 123, 2026]

SOLVERS = [
    "classical_ida_star",
    "single_hybrid_ida_star",
    "batch_hybrid_ida_star",
]


def load_records():
    records = []

    for seed in SEEDS:
        path = RESULTS_DIR / f"ablation_seed_{seed}.csv"

        with path.open("r", newline="", encoding="utf-8") as file:
            for row in csv.DictReader(file):
                for field in [
                    "seed", "test_id", "nodes",
                    "ml_predictions", "inference_calls"
                ]:
                    row[field] = int(row[field])

                row["time_seconds"] = float(row["time_seconds"])
                row["verified"] = row["verified"].lower() == "true"

                records.append(row)

    return records


def classify_difficulty(nodes):
    if nodes < 1000:
        return "easy"
    if nodes <= 10000:
        return "medium"
    return "hard"


def analyze_group(rows, solver):
    times = [r["time_seconds"] for r in rows]
    nodes = [r["nodes"] for r in rows]
    predictions = [r["ml_predictions"] for r in rows]
    calls = [r["inference_calls"] for r in rows]

    total_nodes = sum(nodes)
    total_predictions = sum(predictions)
    total_calls = sum(calls)
    total_time = sum(times)

    return {
        "tests": len(rows),
        "total_nodes": total_nodes,
        "total_time_seconds": total_time,
        "total_ml_predictions": total_predictions,
        "total_inference_calls": total_calls,
        "mean_predictions_per_test": statistics.mean(predictions),
        "mean_inference_calls_per_test": statistics.mean(calls),
        "predictions_per_inference_call": (
            total_predictions / total_calls if total_calls else 0
        ),
        "seconds_per_1000_nodes": (
            total_time / total_nodes * 1000 if total_nodes else 0
        ),
    }


def main():
    print("=" * 75)
    print("CUBEMIND AI - NEURAL INFERENCE OVERHEAD ANALYSIS")
    print("=" * 75)

    records = load_records()
    print(f"Records loaded: {len(records)}")

    grouped = defaultdict(list)

    for row in records:
        if not row["verified"]:
            continue

        grouped[row["solver"]].append(row)

    report = {
        "project": "CubeMind AI",
        "analysis": "Neural inference overhead",
        "total_records": len(records),
        "solver_results": {},
        "difficulty_results": {},
    }

    print("\nOVERALL SOLVER INFERENCE STATISTICS")
    print("=" * 75)

    for solver in SOLVERS:
        result = analyze_group(grouped[solver], solver)
        report["solver_results"][solver] = result

        print(f"\n{solver}")
        print("-" * 55)

        for key, value in result.items():
            print(f"{key:38}: {value}")

    print("\nDIFFICULTY-WISE INFERENCE ANALYSIS")
    print("=" * 75)

    for difficulty in ["easy", "medium", "hard"]:
        report["difficulty_results"][difficulty] = {}

        print(f"\n{difficulty.upper()}")
        print("-" * 60)

        for solver in SOLVERS:
            rows = [
                r for r in grouped[solver]
                if classify_difficulty(
                    next(
                        x["nodes"]
                        for x in grouped["classical_ida_star"]
                        if x["seed"] == r["seed"]
                        and x["test_id"] == r["test_id"]
                    )
                ) == difficulty
            ]

            result = analyze_group(rows, solver)
            report["difficulty_results"][difficulty][solver] = result

            print(
                f"{solver}: "
                f"predictions={result['total_ml_predictions']}, "
                f"calls={result['total_inference_calls']}, "
                f"seconds/1000 nodes="
                f"{result['seconds_per_1000_nodes']:.4f}"
            )

    output_path = RESULTS_DIR / "inference_overhead_report.json"

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\nReport saved:")
    print(output_path)


if __name__ == "__main__":
    main()
