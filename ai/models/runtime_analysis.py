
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
        csv_path = RESULTS_DIR / f"ablation_seed_{seed}.csv"

        if not csv_path.exists():
            raise FileNotFoundError(csv_path)

        with csv_path.open("r", newline="", encoding="utf-8") as file:
            for row in csv.DictReader(file):
                row["seed"] = int(row["seed"])
                row["test_id"] = int(row["test_id"])
                row["nodes"] = int(row["nodes"])
                row["time_seconds"] = float(row["time_seconds"])
                row["solution_length"] = int(row["solution_length"])
                row["verified"] = row["verified"].lower() == "true"
                records.append(row)

    return records


def summarize_solver(records):
    print("\nSOLVER RUNTIME SUMMARY")
    print("=" * 75)

    summaries = {}

    for solver in SOLVERS:
        rows = [r for r in records if r["solver"] == solver]

        times = [r["time_seconds"] for r in rows]
        nodes = [r["nodes"] for r in rows]

        summary = {
            "tests": len(rows),
            "verified": sum(r["verified"] for r in rows),
            "mean_time": statistics.mean(times),
            "median_time": statistics.median(times),
            "std_time": statistics.stdev(times),
            "max_time": max(times),
            "mean_nodes": statistics.mean(nodes),
            "median_nodes": statistics.median(nodes),
            "max_nodes": max(nodes),
        }

        summaries[solver] = summary

        print(f"\n{solver}")
        print("-" * 55)
        for key, value in summary.items():
            print(f"{key:20}: {value}")

    return summaries


def show_slowest_cases(records, limit=10):
    print("\nSLOWEST TEST CASES")
    print("=" * 90)

    for solver in SOLVERS:
        rows = sorted(
            [r for r in records if r["solver"] == solver],
            key=lambda r: r["time_seconds"],
            reverse=True,
        )

        print(f"\n{solver}")
        print("-" * 90)

        for row in rows[:limit]:
            print(
                f"Seed={row['seed']:4} "
                f"Test={row['test_id']:02} "
                f"Time={row['time_seconds']:9.3f}s "
                f"Nodes={row['nodes']:9} "
                f"Scramble={row['scramble']}"
            )


def compare_matching_cases(records):
    grouped = defaultdict(dict)

    for row in records:
        key = (row["seed"], row["test_id"])
        grouped[key][row["solver"]] = row

    print("\nMATCHED SCRAMBLE COMPARISON")
    print("=" * 90)

    comparisons = []

    for key, solvers in sorted(grouped.items()):
        if not all(s in solvers for s in SOLVERS):
            continue

        classical = solvers["classical_ida_star"]
        single = solvers["single_hybrid_ida_star"]
        batch = solvers["batch_hybrid_ida_star"]

        classical_time = classical["time_seconds"]
        batch_time = batch["time_seconds"]

        if classical_time > 0:
            time_reduction = (
                (classical_time - batch_time) / classical_time
            ) * 100
        else:
            time_reduction = 0.0

        comparisons.append({
            "seed": key[0],
            "test_id": key[1],
            "scramble": classical["scramble"],
            "classical_time": classical_time,
            "single_time": single["time_seconds"],
            "batch_time": batch_time,
            "classical_nodes": classical["nodes"],
            "batch_nodes": batch["nodes"],
            "batch_time_reduction_percent": time_reduction,
        })

    comparisons.sort(
        key=lambda x: x["classical_time"],
        reverse=True,
    )

    print("\nTop 10 slowest classical cases and their hybrid performance:")

    for item in comparisons[:10]:
        print(
            f"\nSeed {item['seed']} Test {item['test_id']}"
            f"\nScramble: {item['scramble']}"
            f"\nClassical: {item['classical_time']:.3f}s "
            f"({item['classical_nodes']} nodes)"
            f"\nSingle:    {item['single_time']:.3f}s"
            f"\nBatch:     {item['batch_time']:.3f}s "
            f"({item['batch_nodes']} nodes)"
            f"\nBatch runtime reduction: "
            f"{item['batch_time_reduction_percent']:.2f}%"
        )

    return comparisons


def main():
    print("=" * 75)
    print("CUBEMIND AI - RUNTIME VARIANCE ANALYSIS")
    print("=" * 75)

    records = load_records()

    print(f"Total records loaded: {len(records)}")

    summaries = summarize_solver(records)
    show_slowest_cases(records)

    comparisons = compare_matching_cases(records)

    report = {
        "project": "CubeMind AI",
        "analysis": "Runtime variance and outlier analysis",
        "total_records": len(records),
        "solver_summaries": summaries,
        "matched_case_comparisons": comparisons,
    }

    output_path = RESULTS_DIR / "runtime_analysis_report.json"

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\nAnalysis report saved:")
    print(output_path)


if __name__ == "__main__":
    main()
