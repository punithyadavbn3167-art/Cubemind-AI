# ============================================================
# CubeMind AI
# Stage 06.10 - Solver Performance Benchmarking
# ============================================================

import time
import statistics

from simulator.cube import Cube

from solver.solver import IDAStarSolver

from solver.verifier import verify_solution


# ============================================================
# SINGLE BENCHMARK
# ============================================================

def benchmark_scramble(
    scramble,
    max_depth=10
):
    """
    Benchmark IDA* on one scramble.

    Returns a dictionary containing:
        scramble
        solved
        time_seconds
        nodes_expanded
        solution
        move_count
    """

    cube = Cube()

    cube.execute_sequence(
        scramble
    )

    scrambled_state = (
        cube.get_state()
    )

    solver = IDAStarSolver(
        max_depth=max_depth
    )

    start_time = time.perf_counter()

    result = solver.solve(
        cube
    )

    end_time = time.perf_counter()

    elapsed = (
        end_time - start_time
    )

    # Solver must not modify input
    input_unchanged = (
        cube.get_state()
        == scrambled_state
    )

    # Verify solution independently
    solution_valid = False

    if result.solved:

        solution_valid = verify_solution(
            cube,
            result.moves
        )

    return {
        "scramble": scramble,
        "solved": result.solved,
        "time_seconds": elapsed,
        "nodes_expanded": result.nodes_expanded,
        "solution": result.solution,
        "move_count": result.move_count,
        "input_unchanged": input_unchanged,
        "solution_valid": solution_valid
    }


# ============================================================
# MULTIPLE BENCHMARKS
# ============================================================

def benchmark_scrambles(
    scrambles,
    max_depth=10
):
    """
    Benchmark a list of scrambles.
    """

    if not isinstance(
        scrambles,
        list
    ):
        raise TypeError(
            "scrambles must be a list."
        )

    results = []

    for scramble in scrambles:

        result = benchmark_scramble(
            scramble,
            max_depth=max_depth
        )

        results.append(
            result
        )

    return results


# ============================================================
# SUMMARY
# ============================================================

def summarize_results(results):
    """
    Calculate benchmark statistics.
    """

    if not results:

        raise ValueError(
            "results cannot be empty."
        )

    solved_results = [
        result
        for result in results
        if result["solved"]
    ]

    times = [
        result["time_seconds"]
        for result in solved_results
    ]

    nodes = [
        result["nodes_expanded"]
        for result in solved_results
    ]

    move_counts = [
        result["move_count"]
        for result in solved_results
    ]

    total = len(results)

    solved = len(
        solved_results
    )

    failed = (
        total - solved
    )

    summary = {
        "total_tests": total,
        "solved": solved,
        "failed": failed,
        "success_rate": (
            solved / total
            if total > 0
            else 0.0
        ),
        "average_time": (
            statistics.mean(times)
            if times
            else 0.0
        ),
        "minimum_time": (
            min(times)
            if times
            else 0.0
        ),
        "maximum_time": (
            max(times)
            if times
            else 0.0
        ),
        "average_nodes": (
            statistics.mean(nodes)
            if nodes
            else 0.0
        ),
        "minimum_nodes": (
            min(nodes)
            if nodes
            else 0
        ),
        "maximum_nodes": (
            max(nodes)
            if nodes
            else 0
        ),
        "average_solution_length": (
            statistics.mean(move_counts)
            if move_counts
            else 0.0
        ),
        "minimum_solution_length": (
            min(move_counts)
            if move_counts
            else 0
        ),
        "maximum_solution_length": (
            max(move_counts)
            if move_counts
            else 0
        )
    }

    return summary


# ============================================================
# RANDOM BENCHMARK
# ============================================================

def benchmark_random(
    count=10,
    scramble_length=5,
    max_depth=10
):
    """
    Generate random scrambles and benchmark IDA*.
    """

    if not isinstance(
        count,
        int
    ):
        raise TypeError(
            "count must be an integer."
        )

    if count <= 0:
        raise ValueError(
            "count must be greater than 0."
        )

    if not isinstance(
        scramble_length,
        int
    ):
        raise TypeError(
            "scramble_length must be an integer."
        )

    if scramble_length <= 0:
        raise ValueError(
            "scramble_length must be greater than 0."
        )

    results = []

    for _ in range(count):

        cube = Cube()

        scramble = cube.generate_scramble(
            scramble_length
        )

        result = benchmark_scramble(
            scramble,
            max_depth=max_depth
        )

        results.append(
            result
        )

    return results


# ============================================================
# PRINT RESULT
# ============================================================

def print_result(
    result,
    index=None
):
    """
    Print one benchmark result.
    """

    if index is not None:

        prefix = (
            f"Test {index:02d}"
        )

    else:

        prefix = "Test"

    print(
        f"{prefix} | "
        f"Scramble: {result['scramble']} | "
        f"Solved: {result['solved']} | "
        f"Time: {result['time_seconds']:.6f}s | "
        f"Nodes: {result['nodes_expanded']} | "
        f"Moves: {result['move_count']}"
    )


# ============================================================
# PRINT SUMMARY
# ============================================================

def print_summary(summary):
    """
    Print benchmark summary.
    """

    print()

    print(
        "=" * 60
    )

    print(
        "SOLVER PERFORMANCE SUMMARY"
    )

    print(
        "=" * 60
    )

    print(
        f"Total tests           : "
        f"{summary['total_tests']}"
    )

    print(
        f"Solved                : "
        f"{summary['solved']}"
    )

    print(
        f"Failed                : "
        f"{summary['failed']}"
    )

    print(
        f"Success rate          : "
        f"{summary['success_rate'] * 100:.2f}%"
    )

    print()

    print(
        f"Average time          : "
        f"{summary['average_time']:.6f}s"
    )

    print(
        f"Minimum time          : "
        f"{summary['minimum_time']:.6f}s"
    )

    print(
        f"Maximum time          : "
        f"{summary['maximum_time']:.6f}s"
    )

    print()

    print(
        f"Average nodes         : "
        f"{summary['average_nodes']:.2f}"
    )

    print(
        f"Minimum nodes         : "
        f"{summary['minimum_nodes']}"
    )

    print(
        f"Maximum nodes         : "
        f"{summary['maximum_nodes']}"
    )

    print()

    print(
        f"Average solution      : "
        f"{summary['average_solution_length']:.2f} moves"
    )

    print(
        f"Minimum solution      : "
        f"{summary['minimum_solution_length']} moves"
    )

    print(
        f"Maximum solution      : "
        f"{summary['maximum_solution_length']} moves"
    )

    print(
        "=" * 60
    )