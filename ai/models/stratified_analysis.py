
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
                row["seed"] = int(row["seed"])
                row["test_id"] = int(row["test_id"])
                row["nodes"] = int(row["nodes"])
                row["time_seconds"] = float(row["time_seconds"])
                row["verified"] = row["verified"].lower() == "true"
                records.append(row)

    return records


def classify_difficulty(classical_nodes):
    if classical_nodes < 1000:
        return "easy"

    if classical_nodes <= 10000:
        return "medium"

    return "hard"


def build_matched_cases(records):
    grouped = defaultdict(dict)

    for row in records:
        key = (row["seed"], row["test_id"])
        grouped[key][row["solver"]] = row

    cases = []

    for key, solvers in grouped.items():
        if not all(s in solvers for s in SOLVERS):
            continue

        if not all(solvers[s]["verified"] for s in SOLVERS):
            continue

        classical = solvers["classical_ida_star"]
        single = solvers["single_hybrid_ida_star"]
        batch = solvers["batch_hybrid_ida_star"]

        difficulty = classify_difficulty(classical["nodes"])

        cases.append({
            "seed": key[0],
            "test_id": key[1],
            "difficulty": difficulty,
            "classical_nodes": classical["nodes"],
            "batch_nodes": batch["nodes"],
            "classical_time": classical["time_seconds"],
            "single_time": single["time_seconds"],
            "batch_time": batch["time_seconds"],
        })

    return cases


def analyze_group(name, cases):
    classical_times = [x["classical_time"] for x in cases]
    single_times = [x["single_time"] for x in cases]
    batch_times = [x["batch_time"] for x in cases]

    classical_nodes = [x["classical_nodes"] for x in cases]
    batch_nodes = [x["batch_nodes"] for x in cases]

    classical_total = sum(classical_times)
    single_total = sum(single_times)
    batch_total = sum(batch_times)

    batch_wins = sum(
        x["batch_time"] < x["classical_time"] for x in cases
    )

    batch_losses = sum(
        x["batch_time"] > x["classical_time"] for x in cases
    )

    node_reduction = (
        (sum(classical_nodes) - sum(batch_nodes))
        / sum(classical_nodes) * 100
        if sum(classical_nodes) else 0
    )

    runtime_reduction = (
        (classical_total - batch_total)
        / classical_total * 100
        if classical_total else 0
    )

    return {
        "difficulty": name,
        "cases": len(cases),
        "classical_total_time": classical_total,
        "single_total_time": single_total,
        "batch_total_time": batch_total,
        "classical_mean_time": statistics.mean(classical_times),
        "batch_mean_time": statistics.mean(batch_times),
        "batch_faster_cases": batch_wins,
        "batch_slower_cases": batch_losses,
        "aggregate_node_reduction_percent": node_reduction,
        "aggregate_runtime_reduction_percent": runtime_reduction,
    }


def main():
    print("=" * 75)
    print("CUBEMIND AI - STRATIFIED PERFORMANCE ANALYSIS")
    print("=" * 75)

    records = load_records()
    cases = build_matched_cases(records)

    print(f"Matched verified cases: {len(cases)}")

    report = {
        "project": "CubeMind AI",
        "analysis": "Stratified performance by classical search effort",
        "total_cases": len(cases),
        "groups": {},
    }

    for difficulty in ["easy", "medium", "hard"]:
        group = [
            x for x in cases
            if x["difficulty"] == difficulty
        ]

        if not group:
            print(f"\n{difficulty.upper()}: No cases")
            continue

        result = analyze_group(difficulty, group)
        report["groups"][difficulty] = result

        print(f"\n{difficulty.upper()} CASES")
        print("-" * 60)

        for key, value in result.items():
            print(f"{key:42}: {value}")

    output_path = RESULTS_DIR / "stratified_analysis_report.json"

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\nReport saved:")
    print(output_path)


if __name__ == "__main__":
    main()
