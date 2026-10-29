# ============================================================
# CubeMind AI
# Stage 06.15-C - Before vs After Benchmark
# ============================================================

import time

from simulator.cube import Cube

from solver.solver import IDAStarSolver

from solver.verifier import verify_solution


# ============================================================
# 06.14 BASELINE
# ============================================================

BASELINE_AVERAGE_NODES = 14441.36
BASELINE_MAX_NODES = 317710


# ============================================================
# SAME 22 SCRAMBLES USED IN STAGE 06.14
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
# BENCHMARK ONE SCRAMBLE
# ============================================================

def benchmark_scramble(scramble):

    cube = Cube()

    cube.execute_sequence(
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

    elapsed = end_time - start_time

    # --------------------------------------------------------
    # Verify solution independently
    # --------------------------------------------------------

    verified = False

    if result.solved:

        verified = verify_solution(
            cube,
            result.moves
        )

    return {
        "scramble": scramble,
        "solved": result.solved,
        "verified": verified,
        "nodes": result.nodes_expanded,
        "solution_length": len(result.moves),
        "time": elapsed
    }


# ============================================================
# PERCENTAGE CALCULATION
# ============================================================

def percentage_reduction(
    old_value,
    new_value
):

    if old_value == 0:

        return 0.0

    return (
        (old_value - new_value)
        / old_value
    ) * 100.0


# ============================================================
# MAIN BENCHMARK
# ============================================================

def main():

    print("=" * 68)

    print(
        "CUBEMIND AI - STAGE 06.15-C"
    )

    print(
        "BEFORE vs AFTER HEURISTIC BENCHMARK"
    )

    print("=" * 68)

    print()

    print(
        "06.14 BASELINE"
    )

    print(
        f"Average nodes : {BASELINE_AVERAGE_NODES:.2f}"
    )

    print(
        f"Maximum nodes : {BASELINE_MAX_NODES}"
    )

    print()

    print(
        "06.15-B CURRENT SOLVER"
    )

    print(
        "Running same 22 scrambles..."
    )

    print()

    results = []

    for index, scramble in enumerate(
        TEST_SCRAMBLES,
        start=1
    ):

        print(
            f"Test {index:02d}/22 : {scramble}"
        )

        result = benchmark_scramble(
            scramble
        )

        results.append(
            result
        )

        status = (
            "PASS"
            if (
                result["solved"]
                and result["verified"]
            )
            else "FAIL"
        )

        print(
            f"  Status   : {status}"
        )

        print(
            f"  Nodes    : {result['nodes']}"
        )

        print(
            f"  Solution : {result['solution_length']} moves"
        )

        print(
            f"  Time     : {result['time']:.6f} sec"
        )

        print()


    # ========================================================
    # SUCCESS VALIDATION
    # ========================================================

    successful = sum(
        1
        for result in results
        if (
            result["solved"]
            and result["verified"]
        )
    )

    total = len(results)

    success_rate = (
        successful / total
    ) * 100.0


    # ========================================================
    # NODE METRICS
    # ========================================================

    node_values = [
        result["nodes"]
        for result in results
    ]

    average_nodes = (
        sum(node_values)
        / len(node_values)
    )

    minimum_nodes = min(
        node_values
    )

    maximum_nodes = max(
        node_values
    )


    # ========================================================
    # SOLUTION LENGTH METRICS
    # ========================================================

    solution_lengths = [
        result["solution_length"]
        for result in results
    ]

    average_solution_length = (
        sum(solution_lengths)
        / len(solution_lengths)
    )

    minimum_solution_length = min(
        solution_lengths
    )

    maximum_solution_length = max(
        solution_lengths
    )


    # ========================================================
    # TIME METRICS
    # ========================================================

    time_values = [
        result["time"]
        for result in results
    ]

    total_time = sum(
        time_values
    )

    average_time = (
        total_time
        / len(time_values)
    )

    minimum_time = min(
        time_values
    )

    maximum_time = max(
        time_values
    )


    # ========================================================
    # IMPROVEMENT
    # ========================================================

    average_node_reduction = percentage_reduction(
        BASELINE_AVERAGE_NODES,
        average_nodes
    )

    maximum_node_reduction = percentage_reduction(
        BASELINE_MAX_NODES,
        maximum_nodes
    )


    # ========================================================
    # FINAL REPORT
    # ========================================================

    print("=" * 68)

    print(
        "STAGE 06.15-C FINAL PERFORMANCE REPORT"
    )

    print("=" * 68)

    print()

    print(
        "SUCCESS"
    )

    print("-" * 68)

    print(
        f"Total tests          : {total}"
    )

    print(
        f"Successful           : {successful}"
    )

    print(
        f"Success rate         : {success_rate:.2f}%"
    )

    print()

    print(
        "NODE PERFORMANCE"
    )

    print("-" * 68)

    print(
        f"06.14 avg nodes      : {BASELINE_AVERAGE_NODES:.2f}"
    )

    print(
        f"06.15-B avg nodes    : {average_nodes:.2f}"
    )

    print(
        f"Average reduction    : {average_node_reduction:.2f}%"
    )

    print()

    print(
        f"06.14 max nodes      : {BASELINE_MAX_NODES}"
    )

    print(
        f"06.15-B max nodes    : {maximum_nodes}"
    )

    print(
        f"Maximum reduction   : {maximum_node_reduction:.2f}%"
    )

    print()

    print(
        f"Minimum nodes        : {minimum_nodes}"
    )

    print()

    print(
        "SOLUTION LENGTH"
    )

    print("-" * 68)

    print(
        f"Average length       : "
        f"{average_solution_length:.2f} moves"
    )

    print(
        f"Minimum length       : "
        f"{minimum_solution_length} moves"
    )

    print(
        f"Maximum length       : "
        f"{maximum_solution_length} moves"
    )

    print()

    print(
        "TIME PERFORMANCE"
    )

    print("-" * 68)

    print(
        f"Total time           : {total_time:.6f} sec"
    )

    print(
        f"Average time         : {average_time:.6f} sec"
    )

    print(
        f"Minimum time         : {minimum_time:.6f} sec"
    )

    print(
        f"Maximum time         : {maximum_time:.6f} sec"
    )

    print()

    # ========================================================
    # PER-TEST TABLE
    # ========================================================

    print(
        "PER-TEST RESULTS"
    )

    print("-" * 68)

    print(
        f"{'#':>2} | "
        f"{'Scramble':<15} | "
        f"{'Nodes':>8} | "
        f"{'Moves':>5} | "
        f"{'Time':>10} | "
        f"{'OK':>3}"
    )

    print("-" * 68)

    for index, result in enumerate(
        results,
        start=1
    ):

        status = (
            "✓"
            if (
                result["solved"]
                and result["verified"]
            )
            else "✗"
        )

        print(
            f"{index:>2} | "
            f"{result['scramble']:<15} | "
            f"{result['nodes']:>8} | "
            f"{result['solution_length']:>5} | "
            f"{result['time']:>10.6f} | "
            f"{status:>3}"
        )

    print()

    # ========================================================
    # FINAL VALIDATION
    # ========================================================

    if successful != total:

        print("=" * 68)

        print(
            "STAGE 06.15-C: INVALID"
        )

        print(
            "One or more solutions failed verification."
        )

        print("=" * 68)

        return


    print("=" * 68)

    print(
        "✓ ALL 22 BEFORE vs AFTER TESTS PASSED"
    )

    print(
        "STAGE 06.15-C: VALID"
    )

    print("=" * 68)


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":

    main()