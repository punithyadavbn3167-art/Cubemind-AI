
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


def calculate_iqr_outliers(values):
    ordered = sorted(values)

    q1 = statistics.quantiles(ordered, n=4)[0]
    q3 = statistics.quantiles(ordered, n=4)[2]

    iqr = q3 - q1
    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr

    outliers = [v for v in values if v < lower or v > upper]

    return {
        "q1": q1,
        "q3": q3,
        "iqr": iqr,
        "lower_bound": lower,
        "upper_bound": upper,
        "outlier_count": len(outliers),
        "outlier_values": sorted(outliers, reverse=True),
    }


def analyze_solver_correlations(records):
    print("\nNODE COUNT VS RUNTIME CORRELATION")
    print("=" * 75)

    results = {}

    for solver in SOLVERS:
        rows = [
            r for r in records
            if r["solver"] == solver and r["verified"]
        ]

        nodes = [r["nodes"] for r in rows]
        times = [r["time_seconds"] for r in rows]

        pearson = (
            statistics.correlation(nodes, times)
            if len(set(nodes)) > 1 and len(set(times)) > 1
            else None
        )

        outliers = calculate_iqr_outliers(times)

        results[solver] = {
            "pearson_correlation": pearson,
            "runtime_outliers": outliers,
        }

        print(f"\n{solver}")
        print("-" * 55)
        print(f"Pearson correlation : {pearson}")
        print(f"Runtime Q1          : {outliers['q1']:.4f}s")
        print(f"Runtime Q3          : {outliers['q3']:.4f}s")
        print(f"IQR                 : {outliers['iqr']:.4f}s")
        print(f"Outlier count       : {outliers['outlier_count']}")
        print(f"Upper bound         : {outliers['upper_bound']:.4f}s")

    return results


def analyze_matched_cases(records):
    grouped = defaultdict(dict)

    for row in records:
        grouped[(row["seed"], row["test_id"])][row["solver"]] = row

    comparisons = []

    for key, solvers in grouped.items():
        if not all(s in solvers for s in SOLVERS):
            continue

        classical = solvers["classical_ida_star"]
        single = solvers["single_hybrid_ida_star"]
        batch = solvers["batch_hybrid_ida_star"]

        if not all(solvers[s]["verified"] for s in SOLVERS):
            continue

        def reduction(baseline, candidate):
            if baseline == 0:
                return 0.0
            return (baseline - candidate) / baseline * 100

        comparisons.append({
            "seed": key[0],
            "test_id": key[1],
            "classical_time": classical["time_seconds"],
            "batch_time": batch["time_seconds"],
            "single_time": single["time_seconds"],
            "classical_nodes": classical["nodes"],
            "batch_nodes": batch["nodes"],
            "node_reduction_percent": reduction(
                classical["nodes"], batch["nodes"]
            ),
            "time_reduction_percent": reduction(
                classical["time_seconds"], batch["time_seconds"]
            ),
        })

    return comparisons


def summarize_matched_cases(comparisons):
    print("\nMATCHED-CASE PERFORMANCE")
    print("=" * 75)

    node_reductions = [
        x["node_reduction_percent"] for x in comparisons
    ]

    time_reductions = [
        x["time_reduction_percent"] for x in comparisons
    ]

    batch_wins = sum(x > 0 for x in time_reductions)
    batch_losses = sum(x < 0 for x in time_reductions)
    ties = sum(x == 0 for x in time_reductions)

    print(f"Matched cases             : {len(comparisons)}")
    print(f"Batch faster              : {batch_wins}")
    print(f"Batch slower              : {batch_losses}")
    print(f"Equal runtime             : {ties}")
    print(f"Mean node reduction       : {statistics.mean(node_reductions):.2f}%")
    print(f"Median node reduction     : {statistics.median(node_reductions):.2f}%")
    print(f"Mean runtime reduction    : {statistics.mean(time_reductions):.2f}%")
    print(f"Median runtime reduction  : {statistics.median(time_reductions):.2f}%")

    return {
        "matched_cases": len(comparisons),
        "batch_faster": batch_wins,
        "batch_slower": batch_losses,
        "equal_runtime": ties,
        "mean_node_reduction_percent": statistics.mean(node_reductions),
        "median_node_reduction_percent": statistics.median(node_reductions),
        "mean_runtime_reduction_percent": statistics.mean(time_reductions),
        "median_runtime_reduction_percent": statistics.median(time_reductions),
    }


def main():
    print("=" * 75)
    print("CUBEMIND AI - NODE/RUNTIME CORRELATION ANALYSIS")
    print("=" * 75)

    records = load_records()
    print(f"Records loaded: {len(records)}")

    correlations = analyze_solver_correlations(records)

    comparisons = analyze_matched_cases(records)
    matched_summary = summarize_matched_cases(comparisons)

    report = {
        "project": "CubeMind AI",
        "analysis": "Node count and runtime correlation",
        "records": len(records),
        "solver_correlations": correlations,
        "matched_case_summary": matched_summary,
        "matched_case_details": comparisons,
    }

    output_path = RESULTS_DIR / "correlation_analysis_report.json"

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\nReport saved:")
    print(output_path)


if __name__ == "__main__":
    main()
