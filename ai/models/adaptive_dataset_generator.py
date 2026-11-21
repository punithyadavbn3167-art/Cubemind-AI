
import csv
import json
import statistics
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RESULTS_DIR = PROJECT_ROOT / "data" / "ml" / "benchmark_results"

INPUT_CSV = RESULTS_DIR / "adaptive_selection_dataset.csv"
OUTPUT_JSON = RESULTS_DIR / "adaptive_feature_analysis_report.json"


def pearson_correlation(x, y):
    if len(x) < 2:
        return 0.0

    mean_x = statistics.mean(x)
    mean_y = statistics.mean(y)

    numerator = sum(
        (a - mean_x) * (b - mean_y)
        for a, b in zip(x, y)
    )

    denominator_x = sum(
        (a - mean_x) ** 2 for a in x
    ) ** 0.5

    denominator_y = sum(
        (b - mean_y) ** 2 for b in y
    ) ** 0.5

    denominator = denominator_x * denominator_y

    return numerator / denominator if denominator else 0.0


def load_dataset():
    with INPUT_CSV.open(
        "r",
        newline="",
        encoding="utf-8"
    ) as file:
        return list(csv.DictReader(file))


def main():
    print("=" * 75)
    print("CUBEMIND AI - ADAPTIVE FEATURE ANALYSIS")
    print("=" * 75)

    rows = load_dataset()

    feature_names = [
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

    for row in rows:
        for name in feature_names:
            row[name] = float(row[name])

        for name in [
            "classical_time",
            "batch_time",
            "classical_nodes",
            "batch_nodes",
            "batch_runtime_reduction_percent",
        ]:
            row[name] = float(row[name])

    print(f"\nSamples: {len(rows)}")

    target_names = [
        "classical_time",
        "batch_time",
        "batch_runtime_reduction_percent",
    ]

    report = {
        "project": "CubeMind AI",
        "experiment": "Adaptive feature usefulness",
        "samples": len(rows),
        "correlations": {},
    }

    print("\nFEATURE CORRELATIONS")
    print("=" * 75)

    for feature in feature_names:
        x = [row[feature] for row in rows]

        report["correlations"][feature] = {}

        print(f"\n{feature}")

        for target in target_names:
            y = [row[target] for row in rows]

            correlation = pearson_correlation(x, y)

            report["correlations"][feature][target] = correlation

            print(f"{target:40}: {correlation:.4f}")

    print("\nFEATURE DISTRIBUTION")
    print("=" * 75)

    report["feature_statistics"] = {}

    for feature in feature_names:
        values = [row[feature] for row in rows]

        stats = {
            "mean": statistics.mean(values),
            "median": statistics.median(values),
            "minimum": min(values),
            "maximum": max(values),
        }

        report["feature_statistics"][feature] = stats

        print(
            f"{feature:30} "
            f"mean={stats['mean']:.2f} "
            f"median={stats['median']:.2f} "
            f"range={stats['minimum']:.2f}-{stats['maximum']:.2f}"
        )

    OUTPUT_JSON.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_JSON.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\nReport saved:")
    print(OUTPUT_JSON)


if __name__ == "__main__":
    main()
