# ============================================================
# CubeMind AI
# Stage 06.18 - Final Classical Solver Benchmark
# ============================================================
#
# FINAL VERSION
#
# Features:
#   1. Real process-level timeout
#   2. Independent solution verification
#   3. Correct IDAStarSolver interface
#   4. Corner PDB initialization inside worker
#   5. Fixed random seed
#   6. Depth-wise benchmark
#   7. Nodes / runtime statistics
#   8. No indefinite hanging on difficult scrambles
#
# ============================================================

import random
import time
import multiprocessing as mp

from simulator.cube import Cube

from solver.solver import IDAStarSolver
from solver.moves import VALID_MOVES


# ============================================================
# CONFIGURATION
# ============================================================

RANDOM_SEED = 618

MAX_DEPTH = 10

TIMEOUT_SECONDS = 15

TESTS_PER_DEPTH = 5

SCRAMBLE_DEPTHS = list(
    range(1, MAX_DEPTH + 1)
)


# ============================================================
# STATUS
# ============================================================

STATUS_SOLVED = "SOLVED"
STATUS_TIMEOUT = "TIMEOUT"
STATUS_INVALID = "INVALID"
STATUS_ERROR = "ERROR"


# ============================================================
# SCRAMBLE GENERATION
# ============================================================

def generate_scramble(length):
    """
    Generate a random legal scramble.

    Consecutive moves on the same face
    are avoided.
    """

    scramble = []

    previous_face = None

    while len(scramble) < length:

        move = random.choice(
            VALID_MOVES
        )

        current_face = move[0]

        if current_face == previous_face:
            continue

        scramble.append(move)

        previous_face = current_face

    return scramble


# ============================================================
# CREATE SCRAMBLED CUBE
# ============================================================

def create_scrambled_cube(scramble):
    """
    Create a solved cube and apply
    the scramble.
    """

    cube = Cube()

    for move in scramble:
        cube.move(move)

    return cube


# ============================================================
# INDEPENDENT VERIFICATION
# ============================================================

def independently_verify(
    scramble,
    solution
):
    """
    Independently verify a solution.

    A fresh Cube is created.

    scramble
        ↓
    apply scramble
        ↓
    apply solution
        ↓
    is_solved()
    """

    cube = Cube()

    for move in scramble:
        cube.move(move)

    for move in solution:
        cube.move(move)

    return cube.is_solved()


# ============================================================
# SOLUTION MOVE VALIDATION
# ============================================================

def validate_solution_moves(solution):
    """
    Validate every returned move.
    """

    if solution is None:
        return False

    for move in solution:

        if move not in VALID_MOVES:
            return False

    return True


# ============================================================
# WORKER FUNCTION
# ============================================================

def solver_worker(
    scramble,
    max_depth,
    result_queue
):
    """
    Run IDA* inside a separate process.

    The parent process can terminate this worker
    if it exceeds the timeout.
    """

    try:

        # ----------------------------------------------------
        # Create scrambled cube
        # ----------------------------------------------------

        cube = Cube()

        for move in scramble:
            cube.move(move)

        # ----------------------------------------------------
        # Create IDA* solver
        # ----------------------------------------------------

        solver = IDAStarSolver(
            max_depth=max_depth
        )

        # ----------------------------------------------------
        # Run solver
        # ----------------------------------------------------

        start = time.perf_counter()

        result = solver.solve(
            cube
        )

        elapsed = (
            time.perf_counter()
            - start
        )

        # ----------------------------------------------------
        # Extract actual SolverResult fields
        # ----------------------------------------------------

        solved = getattr(
            result,
            "solved",
            False
        )

        moves = getattr(
            result,
            "moves",
            []
        )

        nodes = getattr(
            result,
            "nodes_expanded",
            0
        )

        algorithm = getattr(
            result,
            "algorithm",
            "UNKNOWN"
        )

        if moves is None:
            moves = []

        moves = list(moves)

        # ----------------------------------------------------
        # Return result to parent
        # ----------------------------------------------------

        result_queue.put(
            {
                "solved": solved,
                "moves": moves,
                "nodes": nodes,
                "time": elapsed,
                "algorithm": algorithm,
            }
        )

    except Exception as exc:

        result_queue.put(
            {
                "error": str(exc)
            }
        )


# ============================================================
# RUN ONE TEST
# ============================================================

def run_single_test(
    test_number,
    depth
):
    """
    Run one benchmark test using
    a separate process.
    """

    scramble = generate_scramble(
        depth
    )

    print()
    print("-" * 72)

    print(
        f"Test {test_number:02d}"
    )

    print(
        f"Scramble depth : {depth}"
    )

    print(
        f"Scramble       : "
        f"{' '.join(scramble)}"
    )

    print("-" * 72)

    # ========================================================
    # CREATE IPC QUEUE
    # ========================================================

    result_queue = mp.Queue()

    # ========================================================
    # CREATE WORKER
    # ========================================================

    process = mp.Process(
        target=solver_worker,
        args=(
            scramble,
            MAX_DEPTH,
            result_queue,
        ),
    )

    # ========================================================
    # START
    # ========================================================

    benchmark_start = (
        time.perf_counter()
    )

    process.start()

    # ========================================================
    # WAIT WITH REAL TIMEOUT
    # ========================================================

    process.join(
        TIMEOUT_SECONDS
    )

    benchmark_elapsed = (
        time.perf_counter()
        - benchmark_start
    )

    # ========================================================
    # TIMEOUT
    # ========================================================

    if process.is_alive():

        print(
            f"TIMEOUT after "
            f"{TIMEOUT_SECONDS}s"
        )

        print(
            "Terminating solver worker..."
        )

        process.terminate()

        process.join()

        # ----------------------------------------------------
        # Clean up queue
        # ----------------------------------------------------

        try:
            result_queue.close()
        except Exception:
            pass

        return {
            "test": test_number,
            "depth": depth,
            "scramble": scramble,
            "solution": [],
            "nodes": 0,
            "time": benchmark_elapsed,
            "status": STATUS_TIMEOUT,
            "solver_solved": False,
            "algorithm": "IDA*",
        }

    # ========================================================
    # WORKER FINISHED
    # ========================================================

    if result_queue.empty():

        print(
            "STATUS : ERROR"
        )

        print(
            "Reason : Solver worker returned "
            "no result."
        )

        return {
            "test": test_number,
            "depth": depth,
            "scramble": scramble,
            "solution": [],
            "nodes": 0,
            "time": benchmark_elapsed,
            "status": STATUS_ERROR,
            "solver_solved": False,
            "algorithm": "IDA*",
        }

    # ========================================================
    # READ RESULT
    # ========================================================

    worker_result = (
        result_queue.get()
    )

    # --------------------------------------------------------
    # Worker exception
    # --------------------------------------------------------

    if "error" in worker_result:

        print(
            "STATUS : ERROR"
        )

        print(
            f"Reason : "
            f"{worker_result['error']}"
        )

        return {
            "test": test_number,
            "depth": depth,
            "scramble": scramble,
            "solution": [],
            "nodes": 0,
            "time": benchmark_elapsed,
            "status": STATUS_ERROR,
            "solver_solved": False,
            "algorithm": "IDA*",
        }

    # ========================================================
    # EXTRACT
    # ========================================================

    solver_solved = worker_result[
        "solved"
    ]

    solution = worker_result[
        "moves"
    ]

    nodes = worker_result[
        "nodes"
    ]

    solver_time = worker_result[
        "time"
    ]

    algorithm = worker_result[
        "algorithm"
    ]

    # ========================================================
    # PRINT SOLVER RESULT
    # ========================================================

    print(
        f"Algorithm       : "
        f"{algorithm}"
    )

    print(
        f"Solver solved   : "
        f"{solver_solved}"
    )

    print(
        f"Nodes expanded  : "
        f"{nodes}"
    )

    print(
        f"Solver time     : "
        f"{solver_time:.4f}s"
    )

    # ========================================================
    # NORMALIZE
    # ========================================================

    if solution is None:
        solution = []

    solution = list(solution)

    solution_length = len(
        solution
    )

    # ========================================================
    # MOVE VALIDATION
    # ========================================================

    if not validate_solution_moves(
        solution
    ):

        print(
            "STATUS : INVALID"
        )

        print(
            "Reason : Invalid move returned."
        )

        return {
            "test": test_number,
            "depth": depth,
            "scramble": scramble,
            "solution": solution,
            "nodes": nodes,
            "time": solver_time,
            "status": STATUS_INVALID,
            "solver_solved": solver_solved,
            "algorithm": algorithm,
        }

    # ========================================================
    # DEPTH SANITY CHECK
    # ========================================================

    if solution_length > MAX_DEPTH:

        print(
            "STATUS : INVALID"
        )

        print(
            f"Reason : Solution length "
            f"{solution_length} > "
            f"MAX_DEPTH {MAX_DEPTH}"
        )

        return {
            "test": test_number,
            "depth": depth,
            "scramble": scramble,
            "solution": solution,
            "nodes": nodes,
            "time": solver_time,
            "status": STATUS_INVALID,
            "solver_solved": solver_solved,
            "algorithm": algorithm,
        }

    # ========================================================
    # INDEPENDENT VERIFICATION
    # ========================================================

    try:

        verified = independently_verify(
            scramble,
            solution
        )

    except Exception as exc:

        print(
            "STATUS : ERROR"
        )

        print(
            f"Verification error: "
            f"{exc}"
        )

        return {
            "test": test_number,
            "depth": depth,
            "scramble": scramble,
            "solution": solution,
            "nodes": nodes,
            "time": solver_time,
            "status": STATUS_ERROR,
            "solver_solved": solver_solved,
            "algorithm": algorithm,
        }

    # ========================================================
    # FINAL CLASSIFICATION
    # ========================================================

    if verified:

        print(
            "STATUS          : SOLVED"
        )

        print(
            f"Solution        : "
            f"{' '.join(solution)}"
        )

        print(
            f"Solution length : "
            f"{solution_length}"
        )

        if not solver_solved:

            print()
            print(
                "WARNING         : Solver reported "
                "solved=False, but independent "
                "verification succeeded."
            )

        status = STATUS_SOLVED

    else:

        print(
            "STATUS          : INVALID"
        )

        print(
            "Reason          : Returned solution "
            "did not solve the cube."
        )

        print(
            f"Solution        : "
            f"{' '.join(solution)}"
        )

        status = STATUS_INVALID

    return {
        "test": test_number,
        "depth": depth,
        "scramble": scramble,
        "solution": solution,
        "nodes": nodes,
        "time": solver_time,
        "status": status,
        "solver_solved": solver_solved,
        "algorithm": algorithm,
    }


# ============================================================
# BENCHMARK
# ============================================================

def run_benchmark():
    """
    Run the complete benchmark.
    """

    random.seed(
        RANDOM_SEED
    )

    results = []

    test_number = 1

    print("=" * 72)
    print(
        "CUBEMIND AI - STAGE 06.18"
    )
    print(
        "FINAL CLASSICAL SOLVER BENCHMARK"
    )
    print("=" * 72)

    print()

    print(
        f"Random seed       : "
        f"{RANDOM_SEED}"
    )

    print(
        f"Maximum depth     : "
        f"{MAX_DEPTH}"
    )

    print(
        f"Timeout/test      : "
        f"{TIMEOUT_SECONDS} sec"
    )

    print(
        f"Tests/depth       : "
        f"{TESTS_PER_DEPTH}"
    )

    print(
        f"Scramble depths   : "
        f"{SCRAMBLE_DEPTHS}"
    )

    print()

    print(
        "Solver            : IDA*"
    )

    print(
        "Heuristic         : Stronger heuristic"
    )

    print(
        "Corner PDB        : ENABLED"
    )

    print(
        "Process timeout   : ENABLED"
    )

    print(
        "Independent verification : ENABLED"
    )

    # ========================================================
    # DEPTH LOOP
    # ========================================================

    for depth in SCRAMBLE_DEPTHS:

        print()
        print("=" * 72)

        print(
            f"SCRAMBLE DEPTH {depth}"
        )

        print("=" * 72)

        for _ in range(
            TESTS_PER_DEPTH
        ):

            result = run_single_test(
                test_number,
                depth
            )

            results.append(
                result
            )

            test_number += 1

    return results


# ============================================================
# DEPTH-WISE SUMMARY
# ============================================================

def print_depth_summary(
    results
):
    """
    Print depth-wise statistics.
    """

    print()
    print("=" * 72)
    print(
        "DEPTH-WISE RESULTS"
    )
    print("=" * 72)

    print()

    print(
        f"{'DEPTH':<10}"
        f"{'TESTS':<10}"
        f"{'SOLVED':<10}"
        f"{'TIMEOUT':<12}"
        f"{'INVALID':<10}"
        f"{'ERROR':<10}"
    )

    print("-" * 62)

    for depth in SCRAMBLE_DEPTHS:

        depth_results = [
            result
            for result in results
            if result["depth"] == depth
        ]

        solved = sum(
            result["status"]
            == STATUS_SOLVED
            for result in depth_results
        )

        timeouts = sum(
            result["status"]
            == STATUS_TIMEOUT
            for result in depth_results
        )

        invalid = sum(
            result["status"]
            == STATUS_INVALID
            for result in depth_results
        )

        errors = sum(
            result["status"]
            == STATUS_ERROR
            for result in depth_results
        )

        print(
            f"{depth:<10}"
            f"{len(depth_results):<10}"
            f"{solved:<10}"
            f"{timeouts:<12}"
            f"{invalid:<10}"
            f"{errors:<10}"
        )


# ============================================================
# FINAL SUMMARY
# ============================================================

def print_summary(
    results
):
    """
    Print complete benchmark summary.
    """

    total = len(results)

    solved_results = [
        result
        for result in results
        if result["status"]
        == STATUS_SOLVED
    ]

    timeout_results = [
        result
        for result in results
        if result["status"]
        == STATUS_TIMEOUT
    ]

    invalid_results = [
        result
        for result in results
        if result["status"]
        == STATUS_INVALID
    ]

    error_results = [
        result
        for result in results
        if result["status"]
        == STATUS_ERROR
    ]

    # ========================================================
    # HEADER
    # ========================================================

    print()
    print()
    print("=" * 72)
    print(
        "FINAL BENCHMARK SUMMARY"
    )
    print("=" * 72)

    print()

    print(
        f"Total tests       : "
        f"{total}"
    )

    print(
        f"Solved            : "
        f"{len(solved_results)}"
    )

    print(
        f"Timeouts          : "
        f"{len(timeout_results)}"
    )

    print(
        f"Invalid results   : "
        f"{len(invalid_results)}"
    )

    print(
        f"Errors            : "
        f"{len(error_results)}"
    )

    # ========================================================
    # SUCCESS RATE
    # ========================================================

    if total > 0:

        success_rate = (
            len(solved_results)
            / total
            * 100
        )

    else:

        success_rate = 0.0

    print()

    print(
        f"Success rate      : "
        f"{success_rate:.2f}%"
    )

    # ========================================================
    # SOLVED PERFORMANCE
    # ========================================================

    if solved_results:

        nodes = [
            result["nodes"]
            for result in solved_results
        ]

        times = [
            result["time"]
            for result in solved_results
        ]

        solution_lengths = [
            len(result["solution"])
            for result in solved_results
        ]

        average_nodes = (
            sum(nodes)
            / len(nodes)
        )

        maximum_nodes = max(nodes)

        average_time = (
            sum(times)
            / len(times)
        )

        maximum_time = max(times)

        average_solution = (
            sum(solution_lengths)
            / len(solution_lengths)
        )

        print()
        print("=" * 72)
        print(
            "SOLVED PERFORMANCE"
        )
        print("=" * 72)

        print()

        print(
            f"Average nodes     : "
            f"{average_nodes:.2f}"
        )

        print(
            f"Maximum nodes     : "
            f"{maximum_nodes}"
        )

        print(
            f"Average time      : "
            f"{average_time:.4f}s"
        )

        print(
            f"Maximum time      : "
            f"{maximum_time:.4f}s"
        )

        print(
            f"Average solution  : "
            f"{average_solution:.2f} moves"
        )

    # ========================================================
    # DEPTH SUMMARY
    # ========================================================

    print_depth_summary(
        results
    )

    # ========================================================
    # FINAL STATUS
    # ========================================================

    print()
    print("=" * 72)

    if (
        len(solved_results) > 0
        and len(invalid_results) == 0
        and len(error_results) == 0
    ):

        print(
            "✓ RETURNED SOLUTIONS "
            "INDEPENDENTLY VERIFIED"
        )

        print(
            "✓ NO INVALID SOLUTIONS"
        )

        print(
            "✓ NO VERIFICATION ERRORS"
        )

        print(
            "✓ REAL PROCESS TIMEOUT ENABLED"
        )

        print()
        print(
            "STAGE 06.18: VALID"
        )

    else:

        print(
            "✗ FINAL BENCHMARK "
            "REQUIRES REVIEW"
        )

        print()
        print(
            "STAGE 06.18: NOT VALID"
        )

    print("=" * 72)


# ============================================================
# WINDOWS MULTIPROCESSING ENTRY POINT
# ============================================================

def main():

    # --------------------------------------------------------
    # Required for Windows multiprocessing.
    # --------------------------------------------------------

    mp.freeze_support()

    results = run_benchmark()

    print_summary(
        results
    )


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":

    main()