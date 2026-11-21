
import numpy as np
import pandas as pd

path = "data/ml/benchmark_results/state_level_efficiency_analysis.csv"

df = pd.read_csv(path)

col = "MeanRuntimeDifference"

values = df[col].dropna()

q1 = values.quantile(0.25)
q3 = values.quantile(0.75)
iqr = q3 - q1

lower = q1 - 1.5 * iqr
upper = q3 + 1.5 * iqr

outlier_mask = (values < lower) | (values > upper)

normal = values[~outlier_mask]
outliers = values[outlier_mask]

def summarize(label, data):
    data = np.asarray(data, dtype=float)

    print(f"\n{label}")
    print("-" * 50)
    print(f"States             : {len(data)}")
    print(f"Mean difference    : {np.mean(data):.6f} sec")
    print(f"Median difference  : {np.median(data):.6f} sec")
    print(f"Hybrid faster      : {(data < 0).sum()}")
    print(f"Classical faster   : {(data > 0).sum()}")
    print(f"Ties               : {(data == 0).sum()}")

print("=" * 60)
print("RUNTIME OUTLIER SENSITIVITY ANALYSIS")
print("=" * 60)

summarize("ALL STATES", values)
summarize("WITHOUT IQR OUTLIERS", normal)
summarize("IQR OUTLIERS ONLY", outliers)

print("\nOutlier contribution:")
print(f"Outlier mean       : {outliers.mean():.6f} sec")
print(f"Non-outlier mean   : {normal.mean():.6f} sec")

print("\nDifficulty group sensitivity:")

for group, group_df in df.groupby("Group"):
    group_values = group_df[col].dropna()

    print(f"\nGroup {group}")
    print(f"  States       : {len(group_values)}")
    print(f"  Mean         : {group_values.mean():.6f} sec")
    print(f"  Median       : {group_values.median():.6f} sec")
    print(f"  Hybrid wins  : {(group_values < 0).sum()}")
    print(f"  Classical wins: {(group_values > 0).sum()}")

print("\nAnalysis complete.")
