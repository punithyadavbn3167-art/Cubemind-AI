# ============================================================
# CubeMind AI
# Stage 06.17 - Deep Random Scramble Solver Stress Test
# ============================================================

import random
import time
import multiprocessing as mp

from simulator.cube import Cube
from solver.solver import IDAStarSolver
from solver.verifier import verify_solution


# ============================================================
# CONFIGURATION
# ============================================================

RANDOM_SEED = 617

# We deliberately test deeper scrambles than previous stages.
SCRAMBLE_LENGTHS = [
    8,
    8,
    8,
    8,
    9,
    9,
    9,
    9,
    10,
    10,
    10,
    10
]

MAX_DEPTH = 10

# Prevent one extremely difficult case from running forever.
TIMEOUT_SECONDS = 15

# Number of deep random tests.
TOTAL_TESTS = len(SCRAMBLE_LENGTHS)


# ============================================================
# MOVE SET
# ============================================================

VALID_MOVES = [
    "U", "U'", "U2",
    "D", "D'", "D2",
    "R", "R'", "R2",
    "L", "L'", "L2",
    "F", "F'", "F2",
    "B", "B'", "B2"
]


# ============================================================
# RESULT CONTAINER
# ============================================================

def solver_worker(scramble, max_depth, queue):
    """
    Runs the solver in a separate process.

    A separate process allows the stress test to terminate
    a solver that takes too long.
    """

    try:
        cube = Cube()

        # Apply scramble.
        cube.execute_sequence(scramble)

        # Keep the original state for protection testing.
        original_state = cube.get_state()

        solver = IDAStarSolver(
            max_depth=max_depth
        )

        start_time = time.perf_counter()

        result = solver.solve(cube)

        elapsed = time.perf_counter() - start_time

        # ----------------------------------------------------
        # Extract result information safely.
        # ----------------------------------------------------

        success = getattr(result, "success", False)

        solution = getattr(result, "solution", "")

        nodes = getattr(
            result,
            "nodes_expanded",
            getattr(result, "nodes", 0)
        )

        # Some implementations may return None.
        if solution is None:
            solution = ""

        if not isinstance(solution, str):
            solution = str(solution)

        # ----------------------------------------------------
        # Verify that solver did not modify the input cube.
        # ----------------------------------------------------

        unchanged = (
            cube.get_state() == original_state
        )

        # ----------------------------------------------------
        # Independent verification.
        # ----------------------------------------------------

        verification_ok = False

        if success and solution.strip():

            verification_cube = Cube()
            verification_cube.execute_sequence(scramble)

            try:
                verification_ok = verify_solution(
                    verification_cube,
                    solution
                )
            except Exception:
                verification_ok = False

        elif success:
            # Solved cube after scramble should still be checked.
            verification_cube = Cube()
            verification_cube.execute_sequence(scramble)

            verification_ok = verification_cube.is_solved()

        queue.put({
            "status": "completed",
            "success": success,
            "solution": solution,
            "nodes": nodes,
            "time": elapsed,
            "unchanged": unchanged,
            "verification": verification_ok
        })

    except Exception as error:

        queue.put({
            "status": "error",
            "success": False,
            "solution": "",
            "nodes": 0,
            "time": 0.0,
            "unchanged": False,
            "verification": False,
            "error": str(error)
        })


# ============================================================
# RUN ONE TEST WITH TIMEOUT
# ============================================================

def run_single_test(scramble, max_depth, timeout_seconds):

    queue = mp.Queue()

    process = mp.Process(
        target=solver_worker,
        args=(
            scramble,
            max_depth,
            queue
        )
    )

    process.start()

    process.join(timeout_seconds)

    # --------------------------------------------------------
    # Timeout protection.
    # --------------------------------------------------------

    if process.is_alive():

        process.terminate()
        process.join()

        return {
            "status": "timeout",
            "success": False,
            "solution": "",
            "nodes": 0,
            "time": timeout_seconds,
            "unchanged": False,
            "verification": False
        }

    # --------------------------------------------------------
    # Worker failed without returning anything.
    # --------------------------------------------------------

    if queue.empty():

        return {
            "status": "error",
            "success": False,
            "solution": "",
            "nodes": 0,
            "time": 0.0,
            "unchanged": False,
            "verification": False,
            "error": "Worker returned no result."
        }

    return queue.get()


# ============================================================
# RANDOM SCRAMBLE GENERATOR
# ============================================================

def generate_deep_scramble(length, rng):

    moves = []

    previous_face = None

    faces = ["U", "D", "R", "L", "F", "B"]

    while len(moves) < length:

        face = rng.choice(faces)

        # Avoid consecutive moves on the same face.
        if face == previous_face:
            continue

        suffix = rng.choice([
            "",
            "'",
            "2"
        ])

        moves.append(face + suffix)

        previous_face = face

    return " ".join(moves)


# ============================================================
# RESULT EXTRACTION
# ============================================================

def solution_length(solution):

    if not solution:
        return 0

    return len(
        solution.strip().split()
    )


# ============================================================
# MAIN TEST
# ============================================================

def main():

    print("=" * 68)
    print("CUBEMIND AI - STAGE 06.17")
    print("DEEP RANDOM SCRAMBLE SOLVER STRESS TEST")
    print("=" * 68)

    print()
    print("Purpose:")
    print("Test IDA* on deeper random cube scrambles.")
    print()
    print(f"Random seed       : {RANDOM_SEED}")
    print(f"Total tests       : {TOTAL_TESTS}")
    print(f"Max solver depth  : {MAX_DEPTH}")
    print(f"Timeout / test    : {TIMEOUT_SECONDS} sec")
    print()

    rng = random.Random(RANDOM_SEED)

    results = []

    total_nodes = 0
    total_time = 0.0
    total_solution_length = 0

    successful = 0
    failed = 0
    timed_out = 0

    hardest_nodes = -1
    hardest_scramble = ""
    hardest_solution = ""

    fastest_time = None
    slowest_time = 0.0

    # ========================================================
    # TEST LOOP
    # ========================================================

    for test_number, scramble_length in enumerate(
        SCRAMBLE_LENGTHS,
        start=1
    ):

        scramble = generate_deep_scramble(
            scramble_length,
            rng
        )

        print("-" * 68)

        print(
            f"Test {test_number:02d}/{TOTAL_TESTS}"
            f" | Scramble length: {scramble_length}"
        )

        print(f"Scramble : {scramble}")

        start = time.perf_counter()

        result = run_single_test(
            scramble,
            MAX_DEPTH,
            TIMEOUT_SECONDS
        )

        wall_time = time.perf_counter() - start

        status = result["status"]

        if status == "timeout":

            timed_out += 1
            failed += 1

            print("Status   : TIMEOUT")
            print(
                f"Time     : {wall_time:.3f} sec"
            )

            results.append({
                "test": test_number,
                "scramble": scramble,
                "length": scramble_length,
                "status": "TIMEOUT",
                "nodes": 0,
                "solution_length": 0,
                "time": wall_time
            })

            continue

        if status == "error":

            failed += 1

            print("Status   : ERROR")

            if "error" in result:
                print(
                    f"Error    : {result['error']}"
                )

            results.append({
                "test": test_number,
                "scramble": scramble,
                "length": scramble_length,
                "status": "ERROR",
                "nodes": 0,
                "solution_length": 0,
                "time": wall_time
            })

            continue

        # ====================================================
        # NORMAL RESULT
        # ====================================================

        success = result["success"]
        solution = result["solution"]
        nodes = result["nodes"]
        elapsed = result["time"]

        solution_moves = solution_length(solution)

        verification = result["verification"]
        unchanged = result["unchanged"]

        total_nodes += nodes
        total_time += elapsed
        total_solution_length += solution_moves

        if fastest_time is None or elapsed < fastest_time:
            fastest_time = elapsed

        if elapsed > slowest_time:
            slowest_time = elapsed

        # ----------------------------------------------------
        # Final test status
        # ----------------------------------------------------

        passed = (
            success
            and verification
            and unchanged
            and solution_moves <= MAX_DEPTH
        )

        if passed:

            successful += 1

            if nodes > hardest_nodes:
                hardest_nodes = nodes
                hardest_scramble = scramble
                hardest_solution = solution

            print("Status   : PASS")

        else:

            failed += 1

            print("Status   : FAIL")

        print(
            f"Nodes    : {nodes}"
        )

        print(
            f"Solution : {solution_moves} moves"
        )

        print(
            f"Time     : {elapsed:.6f} sec"
        )

        print(
            f"Verified : "
            f"{'YES' if verification else 'NO'}"
        )

        print(
            f"Unchanged: "
            f"{'YES' if unchanged else 'NO'}"
        )

        if solution:
            print(
                f"Answer   : {solution}"
            )

        results.append({
            "test": test_number,
            "scramble": scramble,
            "length": scramble_length,
            "status": "PASS" if passed else "FAIL",
            "nodes": nodes,
            "solution_length": solution_moves,
            "time": elapsed
        })

    # ========================================================
    # FINAL REPORT
    # ========================================================

    print()
    print("=" * 68)
    print("STAGE 06.17 FINAL PERFORMANCE REPORT")
    print("=" * 68)

    print()
    print("SUCCESS")
    print("-" * 68)

    print(
        f"Total tests          : {TOTAL_TESTS}"
    )

    print(
        f"Successful           : {successful}"
    )

    print(
        f"Failed               : {failed}"
    )

    print(
        f"Timeouts             : {timed_out}"
    )

    success_rate = (
        successful / TOTAL_TESTS * 100
    )

    print(
        f"Success rate         : {success_rate:.2f}%"
    )

    # ========================================================
    # NODE PERFORMANCE
    # ========================================================

    print()
    print("NODE PERFORMANCE")
    print("-" * 68)

    if successful > 0:

        successful_results = [
            r for r in results
            if r["status"] == "PASS"
        ]

        avg_nodes = (
            sum(r["nodes"] for r in successful_results)
            / len(successful_results)
        )

        max_nodes = max(
            r["nodes"] for r in successful_results
        )

        min_nodes = min(
            r["nodes"] for r in successful_results
        )

        print(
            f"Average nodes       : {avg_nodes:.2f}"
        )

        print(
            f"Minimum nodes       : {min_nodes}"
        )

        print(
            f"Maximum nodes       : {max_nodes}"
        )

    else:

        avg_nodes = 0

        print("No successful solver runs.")

    # ========================================================
    # SOLUTION LENGTH
    # ========================================================

    print()
    print("SOLUTION LENGTH")
    print("-" * 68)

    if successful > 0:

        successful_results = [
            r for r in results
            if r["status"] == "PASS"
        ]

        avg_length = (
            sum(
                r["solution_length"]
                for r in successful_results
            )
            / len(successful_results)
        )

        min_length = min(
            r["solution_length"]
            for r in successful_results
        )

        max_length = max(
            r["solution_length"]
            for r in successful_results
        )

        print(
            f"Average length      : {avg_length:.2f} moves"
        )

        print(
            f"Minimum length      : {min_length} moves"
        )

        print(
            f"Maximum length      : {max_length} moves"
        )

    else:

        print("No successful solutions.")

    # ========================================================
    # TIME PERFORMANCE
    # ========================================================

    print()
    print("TIME PERFORMANCE")
    print("-" * 68)

    print(
        f"Total solver time   : {total_time:.6f} sec"
    )

    if successful > 0:

        print(
            f"Average solve time  : "
            f"{total_time / successful:.6f} sec"
        )

        print(
            f"Fastest solve       : "
            f"{fastest_time:.6f} sec"
        )

        print(
            f"Slowest solve       : "
            f"{slowest_time:.6f} sec"
        )

    # ========================================================
    # HARDEST CASE
    # ========================================================

    print()
    print("HARDEST SUCCESSFUL CASE")
    print("-" * 68)

    if hardest_nodes >= 0:

        print(
            f"Scramble            : "
            f"{hardest_scramble}"
        )

        print(
            f"Nodes               : "
            f"{hardest_nodes}"
        )

        print(
            f"Solution             : "
            f"{hardest_solution}"
        )

        print(
            f"Solution length      : "
            f"{solution_length(hardest_solution)} moves"
        )

    else:

        print("No successful case found.")

    # ========================================================
    # PER-TEST TABLE
    # ========================================================

    print()
    print("PER-TEST RESULTS")
    print("-" * 68)

    print(
        " # | Scramble Length | "
        "Nodes      | Moves | Time       | Status"
    )

    print("-" * 68)

    for result in results:

        print(
            f"{result['test']:2d} | "
            f"{result['length']:15d} | "
            f"{result['nodes']:10d} | "
            f"{result['solution_length']:5d} | "
            f"{result['time']:10.4f} | "
            f"{result['status']}"
        )

    # ========================================================
    # FINAL VALIDATION
    # ========================================================

    print()
    print("=" * 68)

    if (
        successful == TOTAL_TESTS
        and failed == 0
        and timed_out == 0
    ):

        print(
            "✓ ALL STAGE 06.17 TESTS PASSED"
        )

        print(
            "STAGE 06.17: VALID"
        )

    else:

        print(
            "✗ STAGE 06.17 FAILED"
        )

        print(
            "STAGE 06.17: NOT VALID"
        )

        print()
        print(
            "Do not proceed to the next stage until"
        )
        print(
            "the failed/timeout cases are investigated."
        )

    print("=" * 68)


# ============================================================
# WINDOWS / MULTIPROCESSING ENTRY POINT
# ============================================================

if __name__ == "__main__":

    mp.freeze_support()

    main()