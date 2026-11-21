
import math
import numpy as np
import pandas as pd

INPUT = "data/ml/benchmark_results/state_level_efficiency_analysis.csv"

df = pd.read_csv(INPUT)
COL = "MeanRuntimeDifference"

rng = np.random.default_rng(42)
BOOTSTRAPS = 10000


def exact_sign_test(hybrid_wins, classical_wins):
    """Exact two-sided binomial sign test."""
    n = hybrid_wins + classical_wins

    if n == 0:
        return float("nan")

    k = min(hybrid_wins, classical_wins)

    probability = sum(
        math.comb(n, i) for i in range(k + 1)
    ) / (2 ** n)

    return min(1.0, 2 * probability)


def analyze(label, data):
    values = data[COL].dropna().to_numpy(dtype=float)

    if len(values) == 0:
        print(f"\n{label}: No data")
        return

    hybrid_wins = int((values < 0).sum())
    classical_wins = int((values > 0).sum())
    ties = int((values == 0).sum())

    bootstrap_means = np.empty(BOOTSTRAPS)

    for i in range(BOOTSTRAPS):
        sample = rng.choice(values, size=len(values), replace=True)
        bootstrap_means[i] = sample.mean()

    ci_low, ci_high = np.percentile(
        bootstrap_means, [2.5, 97.5]
    )

    p_value = exact_sign_test(hybrid_wins, classical_wins)

    print(f"\n{label}")
    print("-" * 55)
    print(f"States                  : {len(values)}")
    print(f"Mean difference         : {values.mean():.6f} sec")
    print(f"Median difference       : {np.median(values):.6f} sec")
    print(f"Bootstrap 95% CI        : [{ci_low:.6f}, {ci_high:.6f}]")
    print(f"Hybrid faster states    : {hybrid_wins}")
    print(f"Classical faster states : {classical_wins}")
    print(f"Ties                    : {ties}")
    print(f"Exact sign-test p-value : {p_value:.6f}")


print("=" * 65)
print("STATE-LEVEL RUNTIME STATISTICAL VALIDATION")
print("Negative difference favors Hybrid.")
print("=" * 65)

analyze("ALL DIFFICULTY GROUPS", df)

for group in ["A", "B", "C", "D"]:
    analyze(
        f"DIFFICULTY GROUP {group}",
        df[df["Group"] == group]
    )

print("\nAnalysis complete.")
