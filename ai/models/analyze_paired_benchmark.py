
from pathlib import Path

import numpy as np
import pandas as pd


# --------------------------------------------------
# Configuration
# --------------------------------------------------

INPUT = Path(
    "data/ml/benchmark_results/paired_solver_analysis.csv"
)

OUTPUT_DIR = Path("data/ml/benchmark_results")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

BOOTSTRAP_ITERATIONS = 10000
RANDOM_SEED = 42


# --------------------------------------------------
# Helpers
# --------------------------------------------------

def parse_bool(value):
    if isinstance(value, bool):
        return value

    value = str(value).strip().lower()

    if value in ("true", "1", "yes"):
        return True

    if value in ("false", "0", "no"):
        return False

    raise ValueError(f"Unexpected boolean value: {value}")


def bootstrap_ci(values, iterations=BOOTSTRAP_ITERATIONS):
    """Bootstrap a mean by resampling independent cube states."""
    values = np.asarray(values, dtype=float)
    values = values[np.isfinite(values)]

    if len(values) == 0:
        return None, None, None

    rng = np.random.default_rng(RANDOM_SEED)

    samples = rng.choice(
        values,
        size=(iterations, len(values)),
        replace=True
    )

    bootstrap_means = samples.mean(axis=1)

    return (
        float(values.mean()),
        float(np.percentile(bootstrap_means, 2.5)),
        float(np.percentile(bootstrap_means, 97.5))
    )


def report_metric(label, values, unit=""):
    values = np.asarray(values, dtype=float)
    values = values[np.isfinite(values)]

    if len(values) == 0:
        print(f"{label}: No eligible states")
        return

    mean, lower, upper = bootstrap_ci(values)

    print(f"\n{label}")
    print(f"  Eligible states : {len(values)}")
    print(f"  Mean difference : {mean:.6f}{unit}")
    print(f"  Median          : {np.median(values):.6f}{unit}")
    print(f"  Std deviation   : {np.std(values, ddof=1):.6f}{unit}"
          if len(values) > 1 else "  Std deviation   : N/A")
    print(f"  Bootstrap 95% CI: [{lower:.6f}, {upper:.6f}]{unit}")


# --------------------------------------------------
# Load and validate
# --------------------------------------------------

if not INPUT.exists():
    raise FileNotFoundError(f"Input CSV not found: {INPUT}")

df = pd.read_csv(INPUT)

required_columns = [
    "SampleID",
    "Group",
    "Repetition",
    "Outcome",
    "ClassicalSuccess",
    "HybridSuccess",
    "ClassicalNodes",
    "HybridNodes",
    "ClassicalTime",
    "HybridTime",
]

missing = [c for c in required_columns if c not in df.columns]

if missing:
    raise ValueError(f"Missing columns: {missing}")

df["ClassicalSuccess"] = df["ClassicalSuccess"].apply(parse_bool)
df["HybridSuccess"] = df["HybridSuccess"].apply(parse_bool)

for column in [
    "ClassicalNodes",
    "HybridNodes",
    "ClassicalTime",
    "HybridTime",
    "Repetition",
]:
    df[column] = pd.to_numeric(df[column], errors="coerce")

if df.duplicated(["SampleID", "Repetition"]).any():
    raise ValueError("Duplicate SampleID + Repetition records found.")

repetition_counts = df.groupby("SampleID").size()

if not (repetition_counts == 3).all():
    raise ValueError(
        "Expected exactly 3 repetitions per cube state. "
        f"Observed counts: {repetition_counts.value_counts().to_dict()}"
    )

print("=" * 65)
print("CUBEMIND AI — STATE-LEVEL PAIRED BENCHMARK ANALYSIS")
print("=" * 65)

print(f"Total run pairs : {len(df)}")
print(f"Unique states   : {df['SampleID'].nunique()}")
print(f"Repetitions     : {repetition_counts.min()} per state")


# --------------------------------------------------
# Per-state success aggregation
# --------------------------------------------------

df["SuccessDifference"] = (
    df["HybridSuccess"].astype(int)
    - df["ClassicalSuccess"].astype(int)
)

state_rows = []

for sample_id, group in df.groupby("SampleID"):
    classical_count = int(group["ClassicalSuccess"].sum())
    hybrid_count = int(group["HybridSuccess"].sum())

    state_rows.append({
        "SampleID": sample_id,
        "Group": group["Group"].iloc[0],
        "Repetitions": len(group),
        "ClassicalSolved": classical_count,
        "HybridSolved": hybrid_count,
        "ClassicalSuccessRate": classical_count / 3,
        "HybridSuccessRate": hybrid_count / 3,
        "SuccessRateDifference": (
            hybrid_count - classical_count
        ) / 3,
        "StateOutcome": (
            "Hybrid"
            if hybrid_count > classical_count
            else "Classical"
            if classical_count > hybrid_count
            else "Tie"
        ),
    })

states = pd.DataFrame(state_rows)

print("\n" + "=" * 65)
print("STATE-LEVEL SUCCESS RESULTS")
print("=" * 65)

print("\nState outcomes:")
print(states["StateOutcome"].value_counts().to_string())

print("\nAverage success rate across states:")
print(
    f"  Classical: "
    f"{states['ClassicalSuccessRate'].mean() * 100:.2f}%"
)
print(
    f"  Hybrid   : "
    f"{states['HybridSuccessRate'].mean() * 100:.2f}%"
)

report_metric(
    "Success-rate difference (Hybrid - Classical)",
    states["SuccessRateDifference"] * 100,
    " percentage points"
)


# --------------------------------------------------
# Paired nodes and runtime
# Only repetitions where BOTH solvers succeeded
# --------------------------------------------------

joint = df[
    df["ClassicalSuccess"] & df["HybridSuccess"]
].copy()

joint["NodeDifference"] = (
    joint["HybridNodes"] - joint["ClassicalNodes"]
)

joint["RuntimeDifference"] = (
    joint["HybridTime"] - joint["ClassicalTime"]
)

print("\n" + "=" * 65)
print("JOINTLY SOLVED RUNS")
print("=" * 65)

print(f"Jointly solved repetitions: {len(joint)}")
print(f"Unique states represented : {joint['SampleID'].nunique()}")

# First calculate average paired differences within each state.
state_differences = (
    joint.groupby("SampleID")
    .agg(
        Group=("Group", "first"),
        MeanNodeDifference=("NodeDifference", "mean"),
        MeanRuntimeDifference=("RuntimeDifference", "mean"),
        JointlySolvedRepetitions=("Repetition", "count"),
    )
    .reset_index()
)

print("\nNode comparison across jointly solved states:")
print(
    f"  Hybrid fewer nodes : "
    f"{(state_differences['MeanNodeDifference'] < 0).sum()}"
)
print(
    f"  Classical fewer    : "
    f"{(state_differences['MeanNodeDifference'] > 0).sum()}"
)
print(
    f"  Ties               : "
    f"{(state_differences['MeanNodeDifference'] == 0).sum()}"
)

print("\nRuntime comparison across jointly solved states:")
print(
    f"  Hybrid faster      : "
    f"{(state_differences['MeanRuntimeDifference'] < 0).sum()}"
)
print(
    f"  Classical faster   : "
    f"{(state_differences['MeanRuntimeDifference'] > 0).sum()}"
)
print(
    f"  Ties               : "
    f"{(state_differences['MeanRuntimeDifference'] == 0).sum()}"
)

report_metric(
    "Paired node difference (Hybrid - Classical)",
    state_differences["MeanNodeDifference"],
    " nodes"
)

report_metric(
    "Paired runtime difference (Hybrid - Classical)",
    state_differences["MeanRuntimeDifference"],
    " seconds"
)


# --------------------------------------------------
# Difficulty-group analysis
# --------------------------------------------------

print("\n" + "=" * 65)
print("DIFFICULTY-GROUP SUCCESS ANALYSIS")
print("=" * 65)

group_summary = (
    states.groupby("Group")
    .agg(
        States=("SampleID", "count"),
        ClassicalMeanSuccess=("ClassicalSuccessRate", "mean"),
        HybridMeanSuccess=("HybridSuccessRate", "mean"),
        MeanDifference=("SuccessRateDifference", "mean"),
        HybridStateWins=(
            "StateOutcome",
            lambda x: (x == "Hybrid").sum()
        ),
        ClassicalStateWins=(
            "StateOutcome",
            lambda x: (x == "Classical").sum()
        ),
        Ties=("StateOutcome", lambda x: (x == "Tie").sum()),
    )
    .reset_index()
)

print(group_summary.to_string(index=False))


# --------------------------------------------------
# Save detailed outputs
# --------------------------------------------------

states.to_csv(
    OUTPUT_DIR / "state_level_success_analysis.csv",
    index=False
)

state_differences.to_csv(
    OUTPUT_DIR / "state_level_efficiency_analysis.csv",
    index=False
)

group_summary.to_csv(
    OUTPUT_DIR / "state_level_group_analysis.csv",
    index=False
)

print("\n" + "=" * 65)
print("ANALYSIS COMPLETE")
print("=" * 65)

print("Saved:")
print(OUTPUT_DIR / "state_level_success_analysis.csv")
print(OUTPUT_DIR / "state_level_efficiency_analysis.csv")
print(OUTPUT_DIR / "state_level_group_analysis.csv")

print("\nInterpretation:")
print("- Negative node/runtime difference favors Hybrid.")
print("- Positive node/runtime difference favors Classical.")
print("- Success-rate CI is bootstrapped across cube states.")
print("- Efficiency comparisons include only jointly solved states.")
print("- These are descriptive results, not proof of causation.")
