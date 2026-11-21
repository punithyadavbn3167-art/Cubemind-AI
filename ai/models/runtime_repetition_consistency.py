
import pandas as pd
import numpy as np

INPUT = "data/ml/benchmark_results/paired_solver_analysis.csv"

df = pd.read_csv(INPUT)

for col in ["ClassicalSuccess", "HybridSuccess"]:
    df[col] = (
        df[col].astype(str).str.strip().str.lower()
        .map({"true": True, "false": False})
    )

df["ClassicalTime"] = pd.to_numeric(
    df["ClassicalTime"], errors="coerce"
)
df["HybridTime"] = pd.to_numeric(
    df["HybridTime"], errors="coerce"
)

# Only compare runtime where both solvers succeeded.
joint = df[
    df["ClassicalSuccess"]
    & df["HybridSuccess"]
].copy()

joint["RuntimeDifference"] = (
    joint["HybridTime"] - joint["ClassicalTime"]
)

rows = []

for sample_id, group in joint.groupby("SampleID"):
    differences = group["RuntimeDifference"].to_numpy()

    rows.append({
        "SampleID": sample_id,
        "Group": group["Group"].iloc[0],
        "JointCount": len(differences),
        "MeanDifference": differences.mean(),
        "HybridWins": int((differences < 0).sum()),
        "ClassicalWins": int((differences > 0).sum()),
        "Ties": int((differences == 0).sum()),
    })

states = pd.DataFrame(rows)

print("=" * 65)
print("RUNTIME REPETITION CONSISTENCY")
print("=" * 65)

print("\nStates by jointly solved repetition count:")
print(states["JointCount"].value_counts().sort_index().to_string())

for count in [1, 2, 3]:
    subset = states[states["JointCount"] == count]

    if subset.empty:
        continue

    print(f"\n--- {count} jointly solved repetition(s) ---")
    print(f"States: {len(subset)}")
    print(
        f"Mean state difference: "
        f"{subset['MeanDifference'].mean():.6f} seconds"
    )
    print(
        f"Median state difference: "
        f"{subset['MeanDifference'].median():.6f} seconds"
    )
    print(
        f"Hybrid-faster states: "
        f"{(subset['MeanDifference'] < 0).sum()}"
    )
    print(
        f"Classical-faster states: "
        f"{(subset['MeanDifference'] > 0).sum()}"
    )

# Consistency for states with all three jointly solved repetitions.
three = states[states["JointCount"] == 3]

print("\n" + "=" * 65)
print("THREE-REPETITION CONSISTENCY")
print("=" * 65)

if len(three):
    print(f"States: {len(three)}")

    print(
        "Hybrid faster in all 3 repetitions:",
        int((three["HybridWins"] == 3).sum())
    )

    print(
        "Classical faster in all 3 repetitions:",
        int((three["ClassicalWins"] == 3).sum())
    )

    print(
        "Mixed runtime outcomes:",
        int(
            (
                (three["HybridWins"] > 0)
                & (three["ClassicalWins"] > 0)
            ).sum()
        )
    )

    print(
        "Ties or other outcomes:",
        int(
            (
                (three["HybridWins"] == 0)
                & (three["ClassicalWins"] == 0)
            ).sum()
        )
    )

print("\n" + "=" * 65)
print("GROUP B RUNTIME CONSISTENCY")
print("=" * 65)

group_b = states[states["Group"] == "B"]

print(f"Group B jointly solved states: {len(group_b)}")
print(
    f"Mean difference: "
    f"{group_b['MeanDifference'].mean():.6f} seconds"
)
print(
    f"Median difference: "
    f"{group_b['MeanDifference'].median():.6f} seconds"
)
print(
    f"Hybrid faster states: "
    f"{(group_b['MeanDifference'] < 0).sum()}"
)
print(
    f"Classical faster states: "
    f"{(group_b['MeanDifference'] > 0).sum()}"
)

print("\nAnalysis complete.")
