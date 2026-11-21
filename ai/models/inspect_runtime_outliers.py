
import pandas as pd
import numpy as np

path = "data/ml/benchmark_results/state_level_efficiency_analysis.csv"

df = pd.read_csv(path)

col = "MeanRuntimeDifference"

q1 = df[col].quantile(0.25)
q3 = df[col].quantile(0.75)
iqr = q3 - q1

lower = q1 - 1.5 * iqr
upper = q3 + 1.5 * iqr

outliers = df[
    (df[col] < lower) | (df[col] > upper)
].copy()

outliers["OutlierDirection"] = np.where(
    outliers[col] < lower,
    "Hybrid much faster",
    "Classical much faster"
)

print("=" * 65)
print("RUNTIME OUTLIER INVESTIGATION")
print("=" * 65)

print(f"Total states: {len(df)}")
print(f"Outlier states: {len(outliers)}")
print(f"Lower threshold: {lower:.6f}")
print(f"Upper threshold: {upper:.6f}")

print("\nOutlier direction:")
print(outliers["OutlierDirection"].value_counts())

print("\nOutliers by difficulty group:")
print(
    pd.crosstab(
        outliers["Group"],
        outliers["OutlierDirection"]
    ).to_string()
)

columns = [
    "SampleID",
    "Group",
    "JointlySolvedRepetitions",
    "MeanRuntimeDifference"
]

print("\n10 largest Hybrid improvements:")
print(
    outliers.nsmallest(10, col)[columns].to_string(index=False)
)

print("\n10 largest Hybrid slowdowns:")
print(
    outliers.nlargest(10, col)[columns].to_string(index=False)
)

outliers.to_csv(
    "data/ml/benchmark_results/runtime_outlier_states.csv",
    index=False
)

print("\nSaved runtime_outlier_states.csv")
