
# ============================================================
# CubeMind AI
# Part 07.13.5.8.5 - Repeated Paired Solver Benchmark
# Classical IDA* vs Batch Hybrid IDA*
# ============================================================

import csv
import json
import time
import statistics

from pathlib import Path
from datetime import datetime

from simulator.cube import Cube

from solver.solver import IDAStarSolver
from solver.search import copy_cube
from solver.heuristic_components import get_corner_pdb

from ai.models.hybrid_solver import (
    HybridIDAStarSolver,
    verify_solution
)


# ============================================================
# CONFIGURATION
# ============================================================

MAX_DEPTH = 6
REPETITIONS = 5

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RESULTS_DIR = (
    PROJECT_ROOT
    / "data"
    / "ml"
    / "benchmark_results"
)

INPUT_CSV = (
    RESULTS_DIR
    / "adaptive_selection_dataset_expanded_pilot.csv"
)

OUTPUT_CSV = (
    RESULTS_DIR
    / "adaptive_selection_repeated_benchmark_pilot.csv"
)

OUTPUT_JSON = (
    RESULTS_DIR
    / "adaptive_selection_repeated_benchmark_pilot.json"
)

FACE_ORDER = (
    "front",
    "right",
    "back",
    "left",
    "up",
    "down"
)


# ============================================================
# STATE REPRESENTATION
# ============================================================

def get_state_key(cube):

    state = cube.get_state()

    return "".join(
        sticker
        for face in FACE_ORDER
        for sticker in state[face]
    )


# ============================================================
# LOAD SIX A/B STATES
# ============================================================

def load_samples():

    if not INPUT_CSV.exists():
        raise FileNotFoundError(INPUT_CSV)

    with open(
        INPUT_CSV,
        "r",
        newline="",
        encoding="utf-8"
    ) as file:

        samples = list(csv.DictReader(file))

    samples = [
        sample for sample in samples
        if sample["group"] in ("A", "B")
    ]

    if len(samples) != 6:
        raise ValueError(
            f"Expected 6 Group A/B states, found {len(samples)}"
        )

    state_keys = [
        sample["state"] for sample in samples
    ]

    if len(set(state_keys)) != len(state_keys):
        raise ValueError("Duplicate states found in pilot dataset.")

    return samples


# ============================================================
# RUN CLASSICAL IDA*
# ============================================================

def run_classical(solver, original_cube):

    test_cube = copy_cube(original_cube)

    start = time.perf_counter()

    result = solver.solve(test_cube)

    elapsed = time.perf_counter() - start

    solved = bool(result.solved)

    moves = result.moves if solved else []

    verified = (
        verify_solution(original_cube, moves)
        if solved else False
    )

    return {
        "solved": solved,
        "verified": bool(verified),
        "moves": moves,
        "nodes": result.nodes_expanded,
        "time_seconds": elapsed,
        "ml_predictions": 0,
        "inference_calls": 0,
        "error": ""
    }


# ============================================================
# RUN BATCH HYBRID IDA*
# ============================================================

def run_batch_hybrid(solver, original_cube):

    test_cube = copy_cube(original_cube)

    start = time.perf_counter()

    result = solver.solve(test_cube)

    elapsed = time.perf_counter() - start

    solved = bool(result["solved"])

    moves = result["moves"] if solved else []

    verified = (
        verify_solution(original_cube, moves)
        if solved else False
    )

    return {
        "solved": solved,
        "verified": bool(verified),
        "moves": moves,
        "nodes": result["nodes_expanded"],
        "time_seconds": elapsed,
        "ml_predictions": solver.prediction_calls,
        "inference_calls": solver.prediction_batches,
        "error": ""
    }


# ============================================================
# SAFE EXECUTION
# ============================================================

def safe_run(run_function, solver, cube):

    try:

        return run_function(solver, cube)

    except Exception as error:

        return {
            "solved": False,
            "verified": False,
            "moves": [],
            "nodes": getattr(solver, "nodes_expanded", 0),
            "time_seconds": None,
            "ml_predictions": getattr(
                solver, "prediction_calls", 0
            ),
            "inference_calls": getattr(
                solver, "prediction_batches", 0
            ),
            "error": repr(error)
        }


# ============================================================
# RECONSTRUCT AND VALIDATE STATE
# ============================================================

def build_original_cube(sample):

    cube = Cube()

    cube.execute_sequence(sample["scramble"])

    if get_state_key(cube) != sample["state"]:
        raise ValueError(
            f"State reconstruction mismatch: "
            f"{sample['sample_id']}"
        )

    return cube


# ============================================================
# WARM-UP
# ============================================================

def warm_up(classical, hybrid, samples):

    print()
    print("=" * 70)
    print("WARM-UP - EXCLUDED FROM MEASURED RESULTS")
    print("=" * 70)

    # Initialize lazy corner pattern database.
    get_corner_pdb()

    # Use a real pilot state to warm both solver paths.
    warmup_cube = build_original_cube(samples[0])

    classical_result = safe_run(
        run_classical,
        classical,
        warmup_cube
    )

    hybrid_result = safe_run(
        run_batch_hybrid,
        hybrid,
        warmup_cube
    )

    print(
        "Classical warm-up:",
        "verified =", classical_result["verified"],
        "error =", classical_result["error"]
    )

    print(
        "Hybrid warm-up:",
        "verified =", hybrid_result["verified"],
        "error =", hybrid_result["error"]
    )

    if classical_result["error"]:
        raise RuntimeError("Classical warm-up failed.")

    if hybrid_result["error"]:
        raise RuntimeError("Hybrid warm-up failed.")

    print("Warm-up completed. Measurements start next.")


# ============================================================
# RUN ONE PAIRED REPETITION
# ============================================================

def benchmark_repetition(
    sample,
    classical,
    hybrid,
    sample_index,
    repetition
):

    original_cube = build_original_cube(sample)

    # Alternate order by both sample and repetition.
    if (sample_index + repetition) % 2 == 0:

        execution_order = [
            ("classical_ida_star", run_classical, classical),
            ("batch_hybrid_ida_star", run_batch_hybrid, hybrid)
        ]

    else:

        execution_order = [
            ("batch_hybrid_ida_star", run_batch_hybrid, hybrid),
            ("classical_ida_star", run_classical, classical)
        ]

    results = {}

    for solver_name, run_function, solver in execution_order:

        results[solver_name] = safe_run(
            run_function,
            solver,
            original_cube
        )

    records = []

    for solver_name in (
        "classical_ida_star",
        "batch_hybrid_ida_star"
    ):

        result = results[solver_name]

        records.append({
            "sample_id": sample["sample_id"],
            "group": sample["group"],
            "repetition": repetition + 1,
            "sample_index": sample_index,
            "scramble_length": sample["scramble_length"],
            "scramble": sample["scramble"],
            "state": sample["state"],
            "solver": solver_name,
            "solved": result["solved"],
            "verified": result["verified"],
            "solution": " ".join(result["moves"]),
            "solution_length": len(result["moves"]),
            "nodes": result["nodes"],
            "time_seconds": result["time_seconds"],
            "ml_predictions": result["ml_predictions"],
            "inference_calls": result["inference_calls"],
            "error": result["error"]
        })

    return records


# ============================================================
# STATISTICS
# ============================================================

def calculate_statistics(values):

    if not values:
        return {
            "mean": None,
            "median": None,
            "std": None
        }

    return {
        "mean": statistics.mean(values),
        "median": statistics.median(values),
        "std": (
            statistics.stdev(values)
            if len(values) > 1 else 0.0
        )
    }


def summarize_records(records):

    valid_times = [
        row["time_seconds"]
        for row in records
        if row["time_seconds"] is not None
    ]

    valid_nodes = [
        row["nodes"]
        for row in records
        if not row["error"]
    ]

    valid_lengths = [
        row["solution_length"]
        for row in records
        if row["verified"]
    ]

    return {
        "total_runs": len(records),
        "solved": sum(row["solved"] for row in records),
        "verified": sum(row["verified"] for row in records),
        "failed": sum(not row["solved"] for row in records),
        "errors": sum(bool(row["error"]) for row in records),
        "nodes": calculate_statistics(valid_nodes),
        "runtime_seconds": calculate_statistics(valid_times),
        "verified_solution_length": calculate_statistics(
            valid_lengths
        )
    }


# ============================================================
# PER-STATE SUMMARY
# ============================================================

def build_state_summaries(records, samples):

    summaries = []

    for sample in samples:

        sample_records = [
            row for row in records
            if row["sample_id"] == sample["sample_id"]
        ]

        for solver_name in (
            "classical_ida_star",
            "batch_hybrid_ida_star"
        ):

            solver_records = [
                row for row in sample_records
                if row["solver"] == solver_name
            ]

            summary = summarize_records(solver_records)

            summaries.append({
                "sample_id": sample["sample_id"],
                "group": sample["group"],
                "solver": solver_name,
                **summary
            })

    return summaries


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 70)
    print("CUBEMIND AI - REPEATED PAIRED SOLVER BENCHMARK")
    print("=" * 70)

    samples = load_samples()

    print("Unique states:", len(samples))
    print("Repetitions per state per solver:", REPETITIONS)
    print("Maximum depth:", MAX_DEPTH)

    classical = IDAStarSolver(
        max_depth=MAX_DEPTH
    )

    hybrid = HybridIDAStarSolver(
        max_depth=MAX_DEPTH,
        batch_inference=True
    )

    # Warm-up is deliberately outside measured runs.
    warm_up(classical, hybrid, samples)

    all_records = []

    total_pairs = len(samples) * REPETITIONS
    pair_number = 0

    for sample_index, sample in enumerate(samples):

        for repetition in range(REPETITIONS):

            pair_number += 1

            print()
            print(
                f"Pair {pair_number}/{total_pairs} "
                f"| State {sample['sample_id']} "
                f"| Group {sample['group']} "
                f"| Repetition {repetition + 1}/{REPETITIONS}"
            )

            records = benchmark_repetition(
                sample,
                classical,
                hybrid,
                sample_index,
                repetition
            )

            all_records.extend(records)

            for record in records:

                print(
                    f"  {record['solver']}: "
                    f"solved={record['solved']} "
                    f"verified={record['verified']} "
                    f"nodes={record['nodes']} "
                    f"time={record['time_seconds']} "
                    f"error={record['error']}"
                )

    # --------------------------------------------------------
    # SAVE RAW CSV
    # --------------------------------------------------------

    if not all_records:
        raise RuntimeError("No benchmark records were generated.")

    with open(
        OUTPUT_CSV,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(all_records[0].keys())
        )

        writer.writeheader()
        writer.writerows(all_records)

    # --------------------------------------------------------
    # OVERALL SUMMARIES
    # --------------------------------------------------------

    overall_summaries = []

    for solver_name in (
        "classical_ida_star",
        "batch_hybrid_ida_star"
    ):

        solver_records = [
            row for row in all_records
            if row["solver"] == solver_name
        ]

        overall_summaries.append({
            "solver": solver_name,
            **summarize_records(solver_records)
        })

    state_summaries = build_state_summaries(
        all_records,
        samples
    )

    # --------------------------------------------------------
    # SAVE JSON REPORT
    # --------------------------------------------------------

    report = {
        "project": "CubeMind AI",
        "part": "07.13.5.8.5",
        "experiment": "repeated_paired_solver_benchmark",
        "created_at": datetime.now().isoformat(),
        "max_depth": MAX_DEPTH,
        "repetitions_per_state": REPETITIONS,
        "number_of_unique_states": len(samples),
        "total_measured_runs": len(all_records),
        "warmup_excluded": True,
        "solver_order": "alternating_by_sample_and_repetition",
        "overall_summaries": overall_summaries,
        "per_state_summaries": state_summaries,
        "results": all_records
    }

    with open(
        OUTPUT_JSON,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(report, file, indent=4)

    # --------------------------------------------------------
    # PRINT OVERALL SUMMARY
    # --------------------------------------------------------

    print()
    print("=" * 70)
    print("OVERALL REPEATED BENCHMARK SUMMARY")
    print("=" * 70)

    for summary in overall_summaries:

        print()
        print(summary["solver"])
        print("-" * 50)

        print("Total runs:", summary["total_runs"])
        print("Solved:", summary["solved"])
        print("Verified:", summary["verified"])
        print("Failed:", summary["failed"])
        print("Errors:", summary["errors"])

        print("Node statistics:", summary["nodes"])
        print("Runtime statistics:", summary["runtime_seconds"])
        print(
            "Verified solution length:",
            summary["verified_solution_length"]
        )

    print()
    print("=" * 70)
    print("PER-STATE SUMMARY")
    print("=" * 70)

    for summary in state_summaries:

        print(
            summary["sample_id"],
            summary["solver"],
            "| verified:",
            summary["verified"],
            "| mean nodes:",
            summary["nodes"]["mean"],
            "| mean runtime:",
            summary["runtime_seconds"]["mean"]
        )

    print()
    print("CSV:", OUTPUT_CSV)
    print("JSON:", OUTPUT_JSON)

    print()
    print("IMPORTANT:")
    print("- Every measured run uses the same original state.")
    print("- Each run receives a fresh cube copy.")
    print("- Warm-up is excluded from measured runtime.")
    print("- Successful solutions are independently verified.")
    print("- Repetitions are not independent cube states.")


if __name__ == "__main__":
    main()
