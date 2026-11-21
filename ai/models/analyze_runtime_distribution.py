
from pathlib import Path
import numpy as np
import pandas as pd

INPUT = Path(
    "data/ml/benchmark_results/state_level_efficiency_analysis.csv"
)

df = pd.read_csv(INPUT)

column = "MeanRuntimeDifference"

if column not in df.columns:
    raise ValueError(f"Missing column: {column}")

values = df[column].dropna().to_numpy(dtype=float)

if len(values) == 0:
    raise ValueError("No runtime differences found.")

rng = np.random.default_rng(42)

# Bootstrap the median by resampling states.
bootstrap_medians = np.empty(10000)

for i in range(10000):
    sample = rng.choice(values, size=len(values), replace=True)
    bootstrap_medians[i] = np.median(sample)

# 10% trimmed mean: remove the lowest and highest 10%.
sorted_values = np.sort(values)
trim_count = int(len(sorted_values) * 0.10)
trimmed_values = sorted_values[trim_count:len(sorted_values) - trim_count]

q1, q2, q3 = np.percentile(values, [25, 50, 75])

print("=" * 60)
print("RUNTIME DISTRIBUTION ANALYSIS")
print("=" * 60)

print(f"Eligible states       : {len(values)}")
print(f"Hybrid faster states  : {(values < 0).sum()}")
print(f"Classical faster      : {(values > 0).sum()}")
print(f"Ties                  : {(values == 0).sum()}")

print("\nRuntime difference = Hybrid - Classical")
print("Negative values favor Hybrid.")

print("\nDistribution:")
print(f"Minimum               : {values.min():.6f} seconds")
print(f"25th percentile       : {q1:.6f} seconds")
print(f"Median                : {q2:.6f} seconds")
print(f"75th percentile       : {q3:.6f} seconds")
print(f"Maximum               : {values.max():.6f} seconds")
print(f"Mean                  : {values.mean():.6f} seconds")
print(f"10% trimmed mean      : {trimmed_values.mean():.6f} seconds")
print(f"Standard deviation    : {values.std(ddof=1):.6f} seconds")

print("\nMedian bootstrap 95% CI:")
print(
    f"[{np.percentile(bootstrap_medians, 2.5):.6f}, "
    f"{np.percentile(bootstrap_medians, 97.5):.6f}] seconds"
)

print("\nOutlier analysis (IQR method):")

iqr = q3 - q1
lower_bound = q1 - 1.5 * iqr
upper_bound = q3 + 1.5 * iqr

outliers = values[
    (values < lower_bound) | (values > upper_bound)
]

print(f"Lower bound           : {lower_bound:.6f}")
print(f"Upper bound           : {upper_bound:.6f}")
print(f"Outlier states        : {len(outliers)}")

print("\nLargest Hybrid runtime improvements:")
for value in np.sort(values)[:10]:
    print(f"{value:.6f} seconds")

print("\nLargest Hybrid runtime slowdowns:")
for value in np.sort(values)[-10:][::-1]:
    print(f"{value:.6f} seconds")

print("\nAnalysis complete.")
