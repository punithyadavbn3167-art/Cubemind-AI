
import random
import time
import csv
import json
import statistics

from pathlib import Path
from datetime import datetime

from simulator.cube import Cube

from solver.solver import IDAStarSolver
from solver.moves import VALID_MOVES
from solver.search import copy_cube
from solver.heuristic import stronger_heuristic

from ai.models.hybrid_solver import (
    HybridIDAStarSolver,
    verify_solution
)


# ==================================================
# CONFIGURATION
# ==================================================

MAX_DEPTH = 10
NUMBER_OF_TESTS = 20

RANDOM_SEEDS = [42, 123, 2026]

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RESULTS_DIR = (
    PROJECT_ROOT
    / "data"
    / "ml"
    / "benchmark_results"
)

SOLVER_NAMES = [
    "classical_ida_star",
    "single_hybrid_ida_star",
    "batch_hybrid_ida_star"
]


# ==================================================
# OUTPUT PATHS
# ==================================================

def get_seed_output_paths(seed):

    csv_path = (
        RESULTS_DIR
        / f"ablation_seed_{seed}.csv"
    )

    json_path = (
        RESULTS_DIR
        / f"ablation_seed_{seed}.json"
    )

    return csv_path, json_path


# ==================================================
# STATE REPRESENTATION
# ==================================================

def get_state_key(cube):

    state = cube.get_state()

    return "".join(
        sticker
        for face in (
            "front",
            "right",
            "back",
            "left",
            "up",
            "down"
        )
        for sticker in state[face]
    )


# ==================================================
# SCRAMBLE GENERATION
# ==================================================

def generate_scrambles(
    seed,
    number_of_tests=NUMBER_OF_TESTS
):

    rng = random.Random(seed)

    scrambles = []
    seen_states = set()

    while len(scrambles) < number_of_tests:

        length = rng.randint(3, 7)

        moves = []
        previous_face = None

        while len(moves) < length:

            move = rng.choice(VALID_MOVES)

            if move[0] == previous_face:
                continue

            moves.append(move)
            previous_face = move[0]

        cube = Cube()

        cube.execute_sequence(
            " ".join(moves)
        )

        key = get_state_key(cube)

        if key in seen_states:
            continue

        seen_states.add(key)

        scrambles.append({
            "sequence": " ".join(moves),
            "cube": cube
        })

    return scrambles


# ==================================================
# CLASSICAL SOLVER
# ==================================================

def run_classical(solver, original_cube):

    test_cube = copy_cube(original_cube)

    start = time.perf_counter()

    result = solver.solve(test_cube)

    elapsed = time.perf_counter() - start

    solved = result.solved
    moves = result.moves

    verified = (
        verify_solution(original_cube, moves)
        if solved else False
    )

    return {
        "solved": solved,
        "verified": verified,
        "moves": moves,
        "nodes": result.nodes_expanded,
        "time": elapsed,
        "predictions": 0,
        "inference_calls": 0
    }


# ==================================================
# HYBRID SOLVER
# ==================================================

def run_hybrid(solver, original_cube):

    test_cube = copy_cube(original_cube)

    start = time.perf_counter()

    result = solver.solve(test_cube)

    elapsed = time.perf_counter() - start

    solved = result["solved"]
    moves = result["moves"]

    verified = (
        verify_solution(original_cube, moves)
        if solved else False
    )

    return {
        "solved": solved,
        "verified": verified,
        "moves": moves,
        "nodes": result["nodes_expanded"],
        "time": elapsed,
        "predictions": solver.prediction_calls,
        "inference_calls": solver.prediction_batches
    }


# ==================================================
# SUMMARY CALCULATION
# ==================================================

def summarize(name, results):

    total_nodes = sum(
        item["nodes"] for item in results
    )

    total_time = sum(
        item["time"] for item in results
    )

    verified = sum(
        1 for item in results
        if item["verified"]
    )

    solution_lengths = [
        len(item["moves"])
        for item in results
        if item["verified"]
    ]

    average_nodes = (
        total_nodes / len(results)
        if results else 0
    )

    average_time = (
        total_time / len(results)
        if results else 0
    )

    average_solution = (
        statistics.mean(solution_lengths)
        if solution_lengths else 0
    )

    total_predictions = sum(
        item["predictions"] for item in results
    )

    total_inference_calls = sum(
        item["inference_calls"] for item in results
    )

    return {
        "solver": name,
        "tests": len(results),
        "verified": verified,
        "total_nodes": total_nodes,
        "total_time": total_time,
        "average_nodes": average_nodes,
        "average_time": average_time,
        "average_solution": average_solution,
        "total_predictions": total_predictions,
        "total_inference_calls": total_inference_calls
    }


# ==================================================
# COMPARISON
# ==================================================

def compare(baseline, candidate):

    node_reduction = (
        (
            baseline["total_nodes"]
            - candidate["total_nodes"]
        )
        / baseline["total_nodes"]
        * 100
        if baseline["total_nodes"] else 0
    )

    time_reduction = (
        (
            baseline["total_time"]
            - candidate["total_time"]
        )
        / baseline["total_time"]
        * 100
        if baseline["total_time"] else 0
    )

    return {
        "node_reduction_percent": node_reduction,
        "time_reduction_percent": time_reduction
    }


# ==================================================
# BUILD RAW RESULTS
# ==================================================

def build_raw_results(
    seed,
    scrambles,
    classical,
    single,
    batch
):

    all_results = []

    configurations = [
        ("classical_ida_star", classical),
        ("single_hybrid_ida_star", single),
        ("batch_hybrid_ida_star", batch)
    ]

    for index, scramble in enumerate(scrambles):

        for solver_name, results in configurations:

            result = results[index]

            all_results.append({
                "seed": seed,
                "test_id": index + 1,
                "scramble": scramble["sequence"],
                "solver": solver_name,
                "solved": result["solved"],
                "verified": result["verified"],
                "solution": " ".join(result["moves"]),
                "solution_length": (
                    len(result["moves"])
                    if result["verified"] else None
                ),
                "nodes": result["nodes"],
                "time_seconds": result["time"],
                "ml_predictions": result["predictions"],
                "inference_calls": result["inference_calls"]
            })

    return all_results


# ==================================================
# SAVE CSV
# ==================================================

def save_csv(records, csv_path):

    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    if not records:
        raise ValueError(
            "No benchmark records to save."
        )

    fieldnames = list(records[0].keys())

    with csv_path.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(records)

    print("CSV saved:", csv_path)


# ==================================================
# SAVE JSON
# ==================================================

def save_json(report, json_path):

    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    with json_path.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            report,
            file,
            indent=4
        )

    print("JSON saved:", json_path)


# ==================================================
# RUN ONE SEED
# ==================================================

def run_seed(seed):

    print("\n\n")
    print("#" * 70)
    print(f"RUNNING EXPERIMENT FOR SEED {seed}")
    print("#" * 70)

    print("Tests:", NUMBER_OF_TESTS)
    print("Maximum depth:", MAX_DEPTH)

    scrambles = generate_scrambles(
        seed=seed,
        number_of_tests=NUMBER_OF_TESTS
    )

    print(
        "Generated scrambles:",
        len(scrambles)
    )

    print("\nInitializing solvers...")

    classical_solver = IDAStarSolver(
        max_depth=MAX_DEPTH
    )

    single_solver = HybridIDAStarSolver(
        max_depth=MAX_DEPTH,
        batch_inference=False
    )

    batch_solver = HybridIDAStarSolver(
        max_depth=MAX_DEPTH,
        batch_inference=True
    )

    print("\nWarming up classical heuristic...")

    warmup_start = time.perf_counter()

    stronger_heuristic(Cube())

    warmup_time = (
        time.perf_counter() - warmup_start
    )

    print(
        "Warm-up time:",
        f"{warmup_time:.4f}s"
    )

    classical_results = []
    single_results = []
    batch_results = []

    for index, item in enumerate(
        scrambles,
        start=1
    ):

        sequence = item["sequence"]
        original_cube = item["cube"]

        print("\n" + "=" * 65)
        print(
            f"SEED {seed} - TEST {index:02d}: {sequence}"
        )
        print("=" * 65)

        classical = run_classical(
            classical_solver,
            original_cube
        )

        classical_results.append(classical)

        print(
            "Classical:",
            f"verified={classical['verified']},",
            f"nodes={classical['nodes']},",
            f"time={classical['time']:.4f}s"
        )

        single = run_hybrid(
            single_solver,
            original_cube
        )

        single_results.append(single)

        print(
            "Single hybrid:",
            f"verified={single['verified']},",
            f"nodes={single['nodes']},",
            f"time={single['time']:.4f}s"
        )

        batch = run_hybrid(
            batch_solver,
            original_cube
        )

        batch_results.append(batch)

        print(
            "Batch hybrid:",
            f"verified={batch['verified']},",
            f"nodes={batch['nodes']},",
            f"time={batch['time']:.4f}s"
        )

    classical_summary = summarize(
        "classical_ida_star",
        classical_results
    )

    single_summary = summarize(
        "single_hybrid_ida_star",
        single_results
    )

    batch_summary = summarize(
        "batch_hybrid_ida_star",
        batch_results
    )

    summaries = {
        "classical_ida_star": classical_summary,
        "single_hybrid_ida_star": single_summary,
        "batch_hybrid_ida_star": batch_summary
    }

    comparisons = {
        "single_vs_classical": compare(
            classical_summary,
            single_summary
        ),
        "batch_vs_classical": compare(
            classical_summary,
            batch_summary
        ),
        "batch_vs_single": compare(
            single_summary,
            batch_summary
        )
    }

    raw_records = build_raw_results(
        seed,
        scrambles,
        classical_results,
        single_results,
        batch_results
    )

    csv_path, json_path = (
        get_seed_output_paths(seed)
    )

    report = {
        "project": "CubeMind AI",
        "experiment": "Multi-seed three-way ablation",
        "timestamp": datetime.now().astimezone().isoformat(),
        "configuration": {
            "number_of_tests": NUMBER_OF_TESTS,
            "max_depth": MAX_DEPTH,
            "random_seed": seed,
            "warmup_time_seconds": warmup_time
        },
        "summaries": summaries,
        "comparisons": comparisons,
        "raw_results": raw_records
    }

    print("\nSEED SUMMARY")
    print("=" * 65)

    for name, summary in summaries.items():

        print(
            name,
            "| Verified:",
            f"{summary['verified']}/{summary['tests']}",
            "| Nodes:",
            summary["total_nodes"],
            "| Time:",
            f"{summary['total_time']:.4f}s"
        )

    print("\nPAIRWISE COMPARISON")

    for name, result in comparisons.items():

        print(
            name,
            "| Node reduction:",
            f"{result['node_reduction_percent']:.2f}%",
            "| Time reduction:",
            f"{result['time_reduction_percent']:.2f}%"
        )

    print("\nSaving seed results...")

    save_csv(raw_records, csv_path)
    save_json(report, json_path)

    print(f"Seed {seed} completed.")

    return report


# ==================================================
# STATISTICAL AGGREGATION
# ==================================================

def calculate_statistics(values):

    if not values:
        return {
            "mean": None,
            "median": None,
            "std_dev": None
        }

    return {
        "mean": statistics.mean(values),
        "median": statistics.median(values),
        "std_dev": (
            statistics.stdev(values)
            if len(values) > 1 else 0
        )
    }


def build_aggregate_report(seed_reports):

    aggregate = {}

    for solver_name in SOLVER_NAMES:

        summaries = [
            report["summaries"][solver_name]
            for report in seed_reports
        ]

        aggregate[solver_name] = {
            "verified_total": sum(
                item["verified"]
                for item in summaries
            ),
            "tests_total": sum(
                item["tests"]
                for item in summaries
            ),
            "total_nodes": calculate_statistics([
                item["total_nodes"]
                for item in summaries
            ]),
            "average_nodes": calculate_statistics([
                item["average_nodes"]
                for item in summaries
            ]),
            "total_time": calculate_statistics([
                item["total_time"]
                for item in summaries
            ]),
            "average_time": calculate_statistics([
                item["average_time"]
                for item in summaries
            ]),
            "average_solution": calculate_statistics([
                item["average_solution"]
                for item in summaries
            ])
        }

    comparison_metrics = [
        "single_vs_classical",
        "batch_vs_classical",
        "batch_vs_single"
    ]

    comparisons = {}

    for comparison_name in comparison_metrics:

        comparisons[comparison_name] = {}

        for metric in [
            "node_reduction_percent",
            "time_reduction_percent"
        ]:

            values = [
                report["comparisons"][comparison_name][metric]
                for report in seed_reports
            ]

            comparisons[comparison_name][metric] = (
                calculate_statistics(values)
            )

    return {
        "project": "CubeMind AI",
        "experiment": "Multi-seed statistical ablation",
        "timestamp": datetime.now().astimezone().isoformat(),
        "configuration": {
            "seeds": RANDOM_SEEDS,
            "tests_per_seed": NUMBER_OF_TESTS,
            "total_tests": (
                len(RANDOM_SEEDS)
                * NUMBER_OF_TESTS
            ),
            "solver_runs": (
                len(RANDOM_SEEDS)
                * NUMBER_OF_TESTS
                * 3
            ),
            "max_depth": MAX_DEPTH
        },
        "solver_statistics": aggregate,
        "comparison_statistics": comparisons
    }


# ==================================================
# MAIN
# ==================================================

def main():

    print("=" * 70)
    print("CUBEMIND AI - MULTI-SEED ABLATION STUDY")
    print("=" * 70)

    print("Seeds:", RANDOM_SEEDS)
    print("Tests per seed:", NUMBER_OF_TESTS)
    print("Maximum depth:", MAX_DEPTH)

    print(
        "Total solver runs:",
        len(RANDOM_SEEDS)
        * NUMBER_OF_TESTS
        * 3
    )

    seed_reports = []

    for seed in RANDOM_SEEDS:

        report = run_seed(seed)

        seed_reports.append(report)

    print("\n\n")
    print("=" * 70)
    print("FINAL MULTI-SEED STATISTICAL REPORT")
    print("=" * 70)

    aggregate_report = build_aggregate_report(
        seed_reports
    )

    for solver_name, metrics in (
        aggregate_report["solver_statistics"].items()
    ):

        print("\n", solver_name)
        print("-" * 55)

        print(
            "Verified:",
            f"{metrics['verified_total']}/"
            f"{metrics['tests_total']}"
        )

        for metric in [
            "average_nodes",
            "total_time",
            "average_time"
        ]:

            values = metrics[metric]

            print(
                metric,
                "| Mean:",
                values["mean"],
                "| Median:",
                values["median"],
                "| Std dev:",
                values["std_dev"]
            )

    aggregate_path = (
        RESULTS_DIR
        / "multi_seed_aggregate_report.json"
    )

    save_json(
        aggregate_report,
        aggregate_path
    )

    print("\nMulti-seed experiment completed.")


if __name__ == "__main__":
    main()
