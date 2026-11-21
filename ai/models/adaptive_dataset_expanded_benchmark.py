# ============================================================
# CubeMind AI
# Part 07.13.5.8.4 - Paired Solver Benchmark
# Pilot: Classical IDA* vs Batch Hybrid IDA*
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
from solver.heuristic import stronger_heuristic

from ai.models.hybrid_solver import (
    HybridIDAStarSolver,
    verify_solution
)


# ============================================================
# CONFIGURATION
# ============================================================

MAX_DEPTH = 6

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
    / "adaptive_selection_benchmark_pilot.csv"
)

OUTPUT_JSON = (
    RESULTS_DIR
    / "adaptive_selection_benchmark_pilot.json"
)


# ============================================================
# STATE REPRESENTATION
# ============================================================

FACE_ORDER = (
    "front",
    "right",
    "back",
    "left",
    "up",
    "down"
)


def get_state_key(cube):

    state = cube.get_state()

    return "".join(
        sticker
        for face in FACE_ORDER
        for sticker in state[face]
    )


# ============================================================
# LOAD PILOT DATASET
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

    if not samples:
        raise ValueError("Pilot dataset is empty.")

    return [
    sample for sample in samples
    if sample["group"] in ("A", "B")
]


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
# SAFE BENCHMARK EXECUTION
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
            "ml_predictions": getattr(solver, "prediction_calls", 0),
            "inference_calls": getattr(solver, "prediction_batches", 0),
            "error": repr(error)
        }


# ============================================================
# BENCHMARK ONE SAMPLE
# ============================================================

def benchmark_sample(sample, classical, hybrid, index):

    original_cube = Cube()

    original_cube.execute_sequence(
        sample["scramble"]
    )

    if get_state_key(original_cube) != sample["state"]:
        raise ValueError(
            f"State reconstruction mismatch: sample {sample['sample_id']}"
        )

    # Alternate solver order to reduce systematic
    # first-run/order effects across the pilot.

    if index % 2 == 0:

        classical_result = safe_run(
            run_classical,
            classical,
            original_cube
        )

        hybrid_result = safe_run(
            run_batch_hybrid,
            hybrid,
            original_cube
        )

    else:

        hybrid_result = safe_run(
            run_batch_hybrid,
            hybrid,
            original_cube
        )

        classical_result = safe_run(
            run_classical,
            classical,
            original_cube
        )

    records = []

    for solver_name, result in (
        ("classical_ida_star", classical_result),
        ("batch_hybrid_ida_star", hybrid_result)
    ):

        moves = result["moves"]

        records.append({
            "sample_id": sample["sample_id"],
            "group": sample["group"],
            "scramble_length": sample["scramble_length"],
            "scramble": sample["scramble"],
            "state": sample["state"],
            "solver": solver_name,
            "solved": result["solved"],
            "verified": result["verified"],
            "solution": " ".join(moves),
            "solution_length": len(moves),
            "nodes": result["nodes"],
            "time_seconds": result["time_seconds"],
            "ml_predictions": result["ml_predictions"],
            "inference_calls": result["inference_calls"],
            "error": result["error"]
        })

    return records


# ============================================================
# SUMMARY
# ============================================================

def summarize_solver(name, records):

    total = len(records)

    solved = sum(
        row["solved"] for row in records
    )

    verified = sum(
        row["verified"] for row in records
    )

    valid_times = [
        row["time_seconds"]
        for row in records
        if row["time_seconds"] is not None
    ]

    valid_nodes = [
        row["nodes"]
        for row in records
    ]

    valid_lengths = [
        row["solution_length"]
        for row in records
        if row["solved"]
    ]

    return {
        "solver": name,
        "total_tests": total,
        "solved": solved,
        "verified": verified,
        "failed": total - solved,
        "mean_nodes": (
            statistics.mean(valid_nodes)
            if valid_nodes else None
        ),
        "median_nodes": (
            statistics.median(valid_nodes)
            if valid_nodes else None
        ),
        "mean_runtime_seconds": (
            statistics.mean(valid_times)
            if valid_times else None
        ),
        "median_runtime_seconds": (
            statistics.median(valid_times)
            if valid_times else None
        ),
        "runtime_std_seconds": (
            statistics.stdev(valid_times)
            if len(valid_times) > 1 else 0.0
        ),
        "mean_solution_length": (
            statistics.mean(valid_lengths)
            if valid_lengths else None
        )
    }


# ============================================================
# MAIN BENCHMARK
# ============================================================

def main():

    print("=" * 70)
    print("CUBEMIND AI - PAIRED SOLVER PILOT BENCHMARK")
    print("=" * 70)

    samples = load_samples()

    print("Pilot samples:", len(samples))
    print("Maximum depth:", MAX_DEPTH)

    classical = IDAStarSolver(
        max_depth=MAX_DEPTH
    )

    hybrid = HybridIDAStarSolver(
        max_depth=MAX_DEPTH,
        batch_inference=True
    )

    # Warm up the classical heuristic before measurement.
    stronger_heuristic(Cube())

    all_records = []

    for index, sample in enumerate(samples):

        print()
        print(
            f"Sample {index + 1}/{len(samples)} "
            f"| Group {sample['group']} "
            f"| Scramble length {sample['scramble_length']}"
        )

        records = benchmark_sample(
            sample,
            classical,
            hybrid,
            index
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
    # SAVE CSV
    # --------------------------------------------------------

    fieldnames = list(all_records[0].keys())

    with open(
        OUTPUT_CSV,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(all_records)

    # --------------------------------------------------------
    # BUILD REPORT
    # --------------------------------------------------------

    classical_records = [
        row for row in all_records
        if row["solver"] == "classical_ida_star"
    ]

    hybrid_records = [
        row for row in all_records
        if row["solver"] == "batch_hybrid_ida_star"
    ]

    summaries = [
        summarize_solver(
            "classical_ida_star",
            classical_records
        ),
        summarize_solver(
            "batch_hybrid_ida_star",
            hybrid_records
        )
    ]

    report = {
        "project": "CubeMind AI",
        "part": "07.13.5.8.4",
        "experiment": "paired_solver_pilot",
        "created_at": datetime.now().isoformat(),
        "max_depth": MAX_DEPTH,
        "number_of_states": len(samples),
        "total_solver_runs": len(all_records),
        "solver_order": "alternating",
        "summaries": summaries,
        "results": all_records
    }

    with open(
        OUTPUT_JSON,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            report,
            file,
            indent=4
        )

    # --------------------------------------------------------
    # PRINT SUMMARY
    # --------------------------------------------------------

    print()
    print("=" * 70)
    print("PILOT BENCHMARK SUMMARY")
    print("=" * 70)

    for summary in summaries:

        print()
        print(summary["solver"])
        print("-" * 45)

        for key, value in summary.items():

            if key != "solver":
                print(f"{key}: {value}")

    print()
    print("CSV:", OUTPUT_CSV)
    print("JSON:", OUTPUT_JSON)

    print()
    print("IMPORTANT:")
    print("A solution counts as successful only when independently verified.")
    print("Review failed runs and errors before drawing comparisons.")


if __name__ == "__main__":
    main()
