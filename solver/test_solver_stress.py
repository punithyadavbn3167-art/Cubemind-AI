# ============================================================
# CubeMind AI
# Stage 06.14 - Solver Stress & Performance Benchmarking
# ============================================================

import time
import statistics

from simulator.cube import Cube

from solver.solver import IDAStarSolver
from solver.verifier import verify_solution


# ============================================================
# CONFIGURATION
# ============================================================

TEST_SCRAMBLES = [
    "R",
    "U",
    "F",
    "L",
    "D",
    "B",

    "R U",
    "F R",
    "U L",
    "D B",

    "R U F",
    "L D B",
    "R F U",
    "B L D",

    "R U R'",
    "F R U'",
    "L D F'",

    "R U F L",
    "D B R U",
    "F L D B",

    "R U F R'",
    "L D B L'"
]


MAX_DEPTH = 10


# ============================================================
# CREATE SCRAMBLED CUBE
# ============================================================

def create_scrambled_cube(scramble):

    if not isinstance(scramble, str):
        raise TypeError(
            "Scramble must be a string."
        )

    cube = Cube()

    cube.execute_sequence(
        scramble
    )

    return cube


# ============================================================
# SOLVE ONE SCRAMBLE
# ============================================================

def solve_scramble(scramble):

    cube = create_scrambled_cube(
        scramble
    )

    solver = IDAStarSolver(
        max_depth=MAX_DEPTH
    )

    start_time = time.perf_counter()

    result = solver.solve(
        cube
    )

    end_time = time.perf_counter()

    elapsed = (
        end_time - start_time
    )

    return (
        cube,
        result,
        elapsed
    )


# ============================================================
# TEST 1
# BASIC STRESS TEST
# ============================================================

def test_basic_stress():

    for index, scramble in enumerate(
        TEST_SCRAMBLES,
        start=1
    ):

        cube, result, elapsed = (
            solve_scramble(
                scramble
            )
        )

        assert result.solved, (
            f"Failed scramble {index}: "
            f"{scramble}"
        )

        assert verify_solution(
            cube,
            result.moves
        ), (
            f"Invalid solution for "
            f"scramble {scramble}"
        )

        print(
            f"✓ Stress test {index:02d} "
            f"| scramble={scramble:<12} "
            f"| solution={' '.join(result.moves):<12} "
            f"| nodes={result.nodes_expanded:<6} "
            f"| time={elapsed:.6f}s"
        )


# ============================================================
# TEST 2
# SOLUTION LENGTH CHECK
# ============================================================

def test_solution_lengths():

    for scramble in TEST_SCRAMBLES:

        cube, result, elapsed = (
            solve_scramble(
                scramble
            )
        )

        assert result.solved

        assert len(
            result.moves
        ) <= MAX_DEPTH

    print(
        "✓ Test 2 - Solution depth limits respected"
    )


# ============================================================
# TEST 3
# NODE EXPANSION TRACKING
# ============================================================

def test_node_tracking():

    node_counts = []

    for scramble in TEST_SCRAMBLES:

        cube, result, elapsed = (
            solve_scramble(
                scramble
            )
        )

        assert result.solved

        assert isinstance(
            result.nodes_expanded,
            int
        )

        assert result.nodes_expanded >= 0

        node_counts.append(
            result.nodes_expanded
        )

    assert len(
        node_counts
    ) == len(
        TEST_SCRAMBLES
    )

    print(
        "✓ Test 3 - Node expansion tracking"
    )


# ============================================================
# TEST 4
# PERFORMANCE MEASUREMENT
# ============================================================

def test_performance_measurement():

    times = []

    for scramble in TEST_SCRAMBLES:

        cube, result, elapsed = (
            solve_scramble(
                scramble
            )
        )

        assert result.solved

        assert elapsed >= 0

        times.append(
            elapsed
        )

    average_time = statistics.mean(
        times
    )

    maximum_time = max(
        times
    )

    minimum_time = min(
        times
    )

    print()
    print(
        "PERFORMANCE SUMMARY"
    )
    print(
        "----------------------------------------"
    )

    print(
        f"Tests          : {len(times)}"
    )

    print(
        f"Minimum time   : {minimum_time:.6f}s"
    )

    print(
        f"Average time   : {average_time:.6f}s"
    )

    print(
        f"Maximum time   : {maximum_time:.6f}s"
    )

    print(
        "✓ Test 4 - Performance measurement"
    )


# ============================================================
# TEST 5
# AVERAGE NODE COUNT
# ============================================================

def test_average_nodes():

    nodes = []

    for scramble in TEST_SCRAMBLES:

        cube, result, elapsed = (
            solve_scramble(
                scramble
            )
        )

        assert result.solved

        nodes.append(
            result.nodes_expanded
        )

    average_nodes = statistics.mean(
        nodes
    )

    minimum_nodes = min(
        nodes
    )

    maximum_nodes = max(
        nodes
    )

    print()
    print(
        "NODE EXPANSION SUMMARY"
    )
    print(
        "----------------------------------------"
    )

    print(
        f"Minimum nodes  : {minimum_nodes}"
    )

    print(
        f"Average nodes  : {average_nodes:.2f}"
    )

    print(
        f"Maximum nodes  : {maximum_nodes}"
    )

    print(
        "✓ Test 5 - Node expansion statistics"
    )


# ============================================================
# TEST 6
# REPEATED PERFORMANCE TEST
# ============================================================

def test_repeated_performance():

    scramble = "R U F R'"

    results = []

    for _ in range(3):

        cube, result, elapsed = (
            solve_scramble(
                scramble
            )
        )

        assert result.solved

        assert verify_solution(
            cube,
            result.moves
        )

        results.append(
            result.nodes_expanded
        )

    assert all(
        isinstance(
            value,
            int
        )
        for value in results
    )

    print(
        "✓ Test 6 - Repeated performance stability"
    )


# ============================================================
# TEST 7
# INPUT IMMUTABILITY
# ============================================================

def test_input_immutability():

    scramble = "R U F"

    cube = create_scrambled_cube(
        scramble
    )

    before = cube.get_state()

    solver = IDAStarSolver(
        max_depth=MAX_DEPTH
    )

    result = solver.solve(
        cube
    )

    after = cube.get_state()

    assert result.solved

    assert before == after

    print(
        "✓ Test 7 - Solver does not modify input cube"
    )


# ============================================================
# TEST 8
# SOLUTION VERIFICATION
# ============================================================

def test_solution_verification():

    for scramble in TEST_SCRAMBLES:

        cube, result, elapsed = (
            solve_scramble(
                scramble
            )
        )

        assert result.solved

        verified = verify_solution(
            cube,
            result.moves
        )

        assert verified, (
            f"Verification failed for "
            f"{scramble}"
        )

    print(
        "✓ Test 8 - Independent solution verification"
    )


# ============================================================
# TEST 9
# SOLVER REUSABILITY
# ============================================================

def test_solver_reusability():

    solver = IDAStarSolver(
        max_depth=MAX_DEPTH
    )

    for scramble in TEST_SCRAMBLES[:8]:

        cube = create_scrambled_cube(
            scramble
        )

        result = solver.solve(
            cube
        )

        assert result.solved

        assert verify_solution(
            cube,
            result.moves
        )

    print(
        "✓ Test 9 - Solver reusable across multiple cubes"
    )


# ============================================================
# TEST 10
# SOLVED CUBE PERFORMANCE
# ============================================================

def test_solved_cube():

    cube = Cube()

    solver = IDAStarSolver(
        max_depth=MAX_DEPTH
    )

    start = time.perf_counter()

    result = solver.solve(
        cube
    )

    elapsed = (
        time.perf_counter()
        - start
    )

    assert result.solved

    assert result.moves == []

    assert result.nodes_expanded == 0

    print(
        f"✓ Test 10 - Solved cube "
        f"| time={elapsed:.6f}s"
    )


# ============================================================
# TEST 11
# FINAL PERFORMANCE REPORT
# ============================================================

def test_performance_report():

    total_time = 0.0

    total_nodes = 0

    successful = 0

    for scramble in TEST_SCRAMBLES:

        cube, result, elapsed = (
            solve_scramble(
                scramble
            )
        )

        total_time += elapsed

        total_nodes += (
            result.nodes_expanded
        )

        if result.solved:
            successful += 1

    total_tests = len(
        TEST_SCRAMBLES
    )

    success_rate = (
        successful
        / total_tests
    ) * 100

    average_time = (
        total_time
        / total_tests
    )

    average_nodes = (
        total_nodes
        / total_tests
    )

    print()
    print(
        "FINAL STRESS TEST REPORT"
    )
    print(
        "========================================"
    )

    print(
        f"Total tests       : {total_tests}"
    )

    print(
        f"Successful        : {successful}"
    )

    print(
        f"Success rate      : {success_rate:.2f}%"
    )

    print(
        f"Total time        : {total_time:.6f}s"
    )

    print(
        f"Average time      : {average_time:.6f}s"
    )

    print(
        f"Total nodes       : {total_nodes}"
    )

    print(
        f"Average nodes     : {average_nodes:.2f}"
    )

    print(
        "========================================"
    )

    assert successful == total_tests

    print(
        "✓ Test 11 - Final performance report"
    )


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 60)

    print(
        "CUBEMIND AI - STAGE 06.14"
    )

    print(
        "SOLVER STRESS & PERFORMANCE BENCHMARKING"
    )

    print("=" * 60)

    print()

    test_basic_stress()

    test_solution_lengths()

    test_node_tracking()

    test_performance_measurement()

    test_average_nodes()

    test_repeated_performance()

    test_input_immutability()

    test_solution_verification()

    test_solver_reusability()

    test_solved_cube()

    test_performance_report()

    print()

    print("=" * 60)

    print(
        "✓ ALL STAGE 06.14 TESTS PASSED"
    )

    print(
        "STAGE 06.14: VALID"
    )

    print("=" * 60)


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()