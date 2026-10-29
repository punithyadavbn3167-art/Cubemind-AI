# ============================================================
# CubeMind AI
# Stage 06.17C-1
# Correct Deep-Solver Benchmark Harness
# Persistent PDB Reuse
# ============================================================

import multiprocessing as mp
import random
import time
import traceback

from simulator.cube import Cube
from solver.solver import IDAStarSolver
from solver.heuristic_components import get_corner_pdb


# ============================================================
# CONFIGURATION
# ============================================================

RANDOM_SEED = 617

SCRAMBLE_LENGTHS = [
    5, 5,
    6, 6,
    7, 7,
    8, 8,
    9, 9,
    10, 10,
]

MAX_DEPTH = 10

TIMEOUT_SECONDS = 15

VALID_MOVES = [
    "U", "U'", "U2",
    "D", "D'", "D2",
    "R", "R'", "R2",
    "L", "L'", "L2",
    "F", "F'", "F2",
    "B", "B'", "B2",
]


# ============================================================
# RESULT STATUS
# ============================================================

STATUS_SOLVED = "SOLVED"
STATUS_FAILED = "FAILED"
STATUS_TIMEOUT = "TIMEOUT"
STATUS_ERROR = "ERROR"
STATUS_INVALID_RESULT = "INVALID_RESULT"


# ============================================================
# MOVE HELPERS
# ============================================================

def inverse_move(move):
    """
    Return the inverse of a single Rubik's Cube move.

    Examples:
        R  -> R'
        R' -> R
        R2 -> R2
    """

    if move.endswith("'"):
        return move[0]

    if move.endswith("2"):
        return move

    return move + "'"


def inverse_scramble(scramble):
    """
    Return the inverse sequence of a scramble.

    Example:

        R U F
        ->
        F' U' R'
    """

    return [
        inverse_move(move)
        for move in reversed(scramble)
    ]


# ============================================================
# SOLUTION NORMALIZATION
# ============================================================

def normalize_solution(solution):
    """
    Convert solver result solution into a clean move list.

    Supported forms:

        ["R", "U", "R'"]
        ("R", "U", "R'")
        "R U R'"
        ""
        None

    Returns:
        list[str]
    """

    if solution is None:
        return []

    if isinstance(solution, str):

        solution = solution.strip()

        if not solution:
            return []

        return solution.split()

    if isinstance(solution, (list, tuple)):

        return list(solution)

    raise TypeError(
        f"Unsupported solution type: "
        f"{type(solution).__name__}"
    )


# ============================================================
# SOLUTION FORMAT VALIDATION
# ============================================================

def validate_solution_moves(solution):
    """
    Verify that every returned move is a legal cube move.

    Returns:

        (True, "")
            if valid

        (False, reason)
            if invalid
    """

    for move in solution:

        if move not in VALID_MOVES:

            return (
                False,
                f"Invalid move returned by solver: {move}"
            )

    return True, ""


# ============================================================
# INDEPENDENT SOLUTION VERIFICATION
# ============================================================

def independently_verify(scramble, solution):
    """
    Independently verify that the reported solution actually
    solves the scrambled cube.

    This deliberately does NOT trust:

        result.success
        solver.verifier.py

    The simulator itself is used as the correctness authority.
    """

    cube = Cube()

    # Apply scramble.
    cube.execute_sequence(
        " ".join(scramble)
    )

    # Apply candidate solution.
    cube.execute_sequence(
        " ".join(solution)
    )

    # Check final physical state.
    return cube.is_solved()


# ============================================================
# WORKER
# ============================================================

def worker_process(task_queue, result_queue):
    """
    Persistent solver worker.

    The Corner PDB is initialized exactly once for this worker.

    All normal benchmark tests then reuse the same in-memory PDB.
    """

    try:

        # --------------------------------------------------------
        # Build / load Corner PDB once
        # --------------------------------------------------------

        print(
            "\n[WORKER] Building/loading Corner PDB once...",
            flush=True,
        )

        pdb_start = time.perf_counter()

        get_corner_pdb()

        pdb_time = (
            time.perf_counter()
            - pdb_start
        )

        print(
            f"[WORKER] Corner PDB ready "
            f"in {pdb_time:.3f}s",
            flush=True,
        )

        # Tell parent process that initialization is complete.
        result_queue.put({
            "type": "READY",
            "pdb_time": pdb_time,
        })

        # --------------------------------------------------------
        # Persistent test loop
        # --------------------------------------------------------

        while True:

            task = task_queue.get()

            # None means shutdown.
            if task is None:
                break

            test_number = task["test_number"]
            scramble = task["scramble"]

            try:

                # ------------------------------------------------
                # Start timing
                # ------------------------------------------------

                start_time = time.perf_counter()

                # ------------------------------------------------
                # Create scrambled cube
                # ------------------------------------------------

                cube = Cube()

                cube.execute_sequence(
                    " ".join(scramble)
                )

                # ------------------------------------------------
                # Create solver
                # ------------------------------------------------

                solver = IDAStarSolver(
                    max_depth=MAX_DEPTH
                )

                # ------------------------------------------------
                # Solve
                # ------------------------------------------------

                result = solver.solve(cube)

                elapsed = (
                    time.perf_counter()
                    - start_time
                )

                # =================================================
                # Extract solver result
                # =================================================

                solver_success = bool(
                    getattr(
                        result,
                        "success",
                        False,
                    )
                )

                raw_solution = getattr(
                    result,
                    "solution",
                    None,
                )

                solution = normalize_solution(
                    raw_solution
                )

                nodes = getattr(
                    result,
                    "nodes_expanded",
                    None,
                )

                if nodes is None:

                    nodes = getattr(
                        result,
                        "nodes",
                        0,
                    )

                # =================================================
                # Solution metadata
                # =================================================

                solution_length = len(solution)

                known_upper_bound = len(
                    scramble
                )

                # =================================================
                # CHECK 1
                # Validate move syntax
                # =================================================

                valid_moves, move_reason = (
                    validate_solution_moves(
                        solution
                    )
                )

                if not valid_moves:

                    result_queue.put({

                        "type": "RESULT",

                        "test_number": test_number,

                        "status": STATUS_INVALID_RESULT,

                        "reason": move_reason,

                        "nodes": nodes,

                        "solution": solution,

                        "solution_length":
                            solution_length,

                        "time": elapsed,

                        "solver_success":
                            solver_success,
                    })

                    continue

                # =================================================
                # CHECK 2
                # Empty solution
                # =================================================

                if solution_length == 0:

                    if independently_verify(
                        scramble,
                        solution,
                    ):

                        # This can only happen if the scramble
                        # itself is already solved.

                        result_queue.put({

                            "type": "RESULT",

                            "test_number":
                                test_number,

                            "status":
                                STATUS_SOLVED,

                            "nodes": nodes,

                            "solution": solution,

                            "solution_length":
                                solution_length,

                            "known_upper_bound":
                                known_upper_bound,

                            "time": elapsed,

                            "solver_success":
                                solver_success,

                            "metadata_warning": (
                                "Solver returned an empty "
                                "solution for a solved state."
                            ),
                        })

                    else:

                        result_queue.put({

                            "type": "RESULT",

                            "test_number":
                                test_number,

                            "status":
                                STATUS_FAILED,

                            "reason": (
                                "Solver returned no solution."
                            ),

                            "nodes": nodes,

                            "solution": solution,

                            "solution_length":
                                solution_length,

                            "time": elapsed,

                            "solver_success":
                                solver_success,
                        })

                    continue

                # =================================================
                # CHECK 3
                # Maximum depth sanity check
                # =================================================

                if solution_length > MAX_DEPTH:

                    result_queue.put({

                        "type": "RESULT",

                        "test_number": test_number,

                        "status":
                            STATUS_INVALID_RESULT,

                        "reason": (
                            "Solver returned a solution "
                            f"of {solution_length} moves, "
                            f"exceeding MAX_DEPTH="
                            f"{MAX_DEPTH}."
                        ),

                        "nodes": nodes,

                        "solution": solution,

                        "solution_length":
                            solution_length,

                        "known_upper_bound":
                            known_upper_bound,

                        "time": elapsed,

                        "solver_success":
                            solver_success,
                    })

                    continue

                # =================================================
                # CHECK 4
                # Independent verification
                #
                # IMPORTANT:
                #
                # We do NOT require solver_success == True.
                #
                # The actual cube state after applying the
                # returned path is the correctness authority.
                # =================================================

                verified = independently_verify(
                    scramble,
                    solution,
                )

                # =================================================
                # VALID SOLUTION
                # =================================================

                if verified:

                    metadata_warning = None

                    # ------------------------------------------------
                    # Detect inconsistent solver metadata.
                    # ------------------------------------------------

                    if not solver_success:

                        metadata_warning = (
                            "Solver reported success=False, "
                            "but the returned solution "
                            "independently solved the cube."
                        )

                    # ------------------------------------------------
                    # Known upper-bound check
                    #
                    # The inverse scramble always gives a valid
                    # solution of length len(scramble).
                    #
                    # Therefore a valid solution should never be
                    # longer than that known upper bound.
                    # ------------------------------------------------

                    if solution_length > known_upper_bound:

                        result_queue.put({

                            "type": "RESULT",

                            "test_number":
                                test_number,

                            "status":
                                STATUS_INVALID_RESULT,

                            "reason": (
                                "Returned solution is "
                                "correct but longer than "
                                "the known inverse-scramble "
                                "upper bound."
                            ),

                            "nodes": nodes,

                            "solution": solution,

                            "solution_length":
                                solution_length,

                            "known_upper_bound":
                                known_upper_bound,

                            "time": elapsed,

                            "solver_success":
                                solver_success,

                            "metadata_warning":
                                metadata_warning,
                        })

                        continue

                    # ------------------------------------------------
                    # Fully valid solved result
                    # ------------------------------------------------

                    result_queue.put({

                        "type": "RESULT",

                        "test_number":
                            test_number,

                        "status":
                            STATUS_SOLVED,

                        "nodes": nodes,

                        "solution": solution,

                        "solution_length":
                            solution_length,

                        "known_upper_bound":
                            known_upper_bound,

                        "time": elapsed,

                        "solver_success":
                            solver_success,

                        "metadata_warning":
                            metadata_warning,
                    })

                # =================================================
                # NON-SOLVING SOLUTION
                # =================================================

                else:

                    result_queue.put({

                        "type": "RESULT",

                        "test_number":
                            test_number,

                        "status":
                            STATUS_INVALID_RESULT,

                        "reason": (
                            "Solver returned a solution "
                            "path, but independent "
                            "verification did not "
                            "produce a solved cube."
                        ),

                        "nodes": nodes,

                        "solution": solution,

                        "solution_length":
                            solution_length,

                        "known_upper_bound":
                            known_upper_bound,

                        "time": elapsed,

                        "solver_success":
                            solver_success,
                    })

            except Exception as exc:

                result_queue.put({

                    "type": "RESULT",

                    "test_number":
                        test_number,

                    "status":
                        STATUS_ERROR,

                    "error":
                        str(exc),

                    "traceback":
                        traceback.format_exc(),
                })

    except Exception as exc:

        result_queue.put({

            "type": "WORKER_ERROR",

            "error":
                str(exc),

            "traceback":
                traceback.format_exc(),
        })


# ============================================================
# START WORKER
# ============================================================

def start_worker():

    task_queue = mp.Queue()

    result_queue = mp.Queue()

    process = mp.Process(
        target=worker_process,
        args=(
            task_queue,
            result_queue,
        ),
    )

    process.start()

    return (
        process,
        task_queue,
        result_queue,
    )


# ============================================================
# WAIT FOR WORKER READY
# ============================================================

def wait_for_worker_ready(
    process,
    result_queue,
    timeout=120,
):

    start = time.perf_counter()

    while True:

        # --------------------------------------------------------
        # Worker unexpectedly stopped
        # --------------------------------------------------------

        if not process.is_alive():

            raise RuntimeError(
                "Worker exited before becoming ready."
            )

        # --------------------------------------------------------
        # Initialization timeout
        # --------------------------------------------------------

        if (
            time.perf_counter()
            - start
            > timeout
        ):

            process.terminate()

            process.join()

            raise TimeoutError(
                "Worker did not finish PDB "
                "initialization within the "
                "allowed time."
            )

        # --------------------------------------------------------
        # Wait for worker message
        # --------------------------------------------------------

        try:

            message = result_queue.get(
                timeout=0.25
            )

        except Exception:

            continue

        # --------------------------------------------------------
        # Ready
        # --------------------------------------------------------

        if message["type"] == "READY":

            return message

        # --------------------------------------------------------
        # Worker initialization failure
        # --------------------------------------------------------

        if (
            message["type"]
            == "WORKER_ERROR"
        ):

            raise RuntimeError(
                message["error"]
            )


# ============================================================
# RUN ONE TEST
# ============================================================

def run_test(
    process,
    task_queue,
    result_queue,
    test_number,
    scramble,
    timeout,
):

    # ------------------------------------------------------------
    # Send task
    # ------------------------------------------------------------

    task_queue.put({

        "test_number":
            test_number,

        "scramble":
            scramble,
    })

    start = time.perf_counter()

    # ------------------------------------------------------------
    # Wait for result
    # ------------------------------------------------------------

    while True:

        # --------------------------------------------------------
        # Timeout
        # --------------------------------------------------------

        if (
            time.perf_counter()
            - start
            > timeout
        ):

            process.terminate()

            process.join()

            return None

        # --------------------------------------------------------
        # Receive message
        # --------------------------------------------------------

        try:

            message = result_queue.get(
                timeout=0.1
            )

        except Exception:

            continue

        # --------------------------------------------------------
        # Normal result
        # --------------------------------------------------------

        if message["type"] == "RESULT":

            return message

        # --------------------------------------------------------
        # Worker error
        # --------------------------------------------------------

        if (
            message["type"]
            == "WORKER_ERROR"
        ):

            return {

                "type":
                    "RESULT",

                "test_number":
                    test_number,

                "status":
                    STATUS_ERROR,

                "error":
                    message["error"],

                "traceback":
                    message.get(
                        "traceback",
                        "",
                    ),
            }


# ============================================================
# SCRAMBLE GENERATION
# ============================================================

def generate_scramble(
    rng,
    length,
):

    faces = [
        "U",
        "D",
        "R",
        "L",
        "F",
        "B",
    ]

    suffixes = [
        "",
        "'",
        "2",
    ]

    scramble = []

    previous_face = None

    while len(scramble) < length:

        face = rng.choice(
            faces
        )

        # Avoid consecutive moves
        # on the same face.
        if face == previous_face:

            continue

        suffix = rng.choice(
            suffixes
        )

        scramble.append(
            face + suffix
        )

        previous_face = face

    return scramble


# ============================================================
# PRINT TEST RESULT
# ============================================================

def print_result(
    index,
    total,
    scramble,
    result,
):

    scramble_text = " ".join(
        scramble
    )

    print()

    print(
        f"Test {index:02d}/{total} : "
        f"{scramble_text}"
    )

    # ------------------------------------------------------------
    # Timeout
    # ------------------------------------------------------------

    if result is None:

        print(
            "  Status   : TIMEOUT"
        )

        print(
            f"  Timeout  : "
            f"{TIMEOUT_SECONDS}s"
        )

        return

    # ------------------------------------------------------------
    # Status
    # ------------------------------------------------------------

    status = result["status"]

    print(
        f"  Status   : {status}"
    )

    # ------------------------------------------------------------
    # Nodes
    # ------------------------------------------------------------

    if "nodes" in result:

        print(
            f"  Nodes    : "
            f"{result['nodes']}"
        )

    # ------------------------------------------------------------
    # Solution length
    # ------------------------------------------------------------

    if "solution_length" in result:

        print(
            f"  Solution : "
            f"{result['solution_length']} moves"
        )

    # ------------------------------------------------------------
    # Runtime
    # ------------------------------------------------------------

    if "time" in result:

        print(
            f"  Time     : "
            f"{result['time']:.4f}s"
        )

    # ------------------------------------------------------------
    # Path
    # ------------------------------------------------------------

    if "solution" in result:

        print(
            "  Path     : "
            + (
                " ".join(
                    result["solution"]
                )
                if result["solution"]
                else "(empty)"
            )
        )

    # ------------------------------------------------------------
    # Solver metadata
    # ------------------------------------------------------------

    if "solver_success" in result:

        print(
            "  Solver OK: "
            f"{result['solver_success']}"
        )

    # ------------------------------------------------------------
    # Known upper bound
    # ------------------------------------------------------------

    if "known_upper_bound" in result:

        print(
            f"  Upper Bd : "
            f"{result['known_upper_bound']} moves"
        )

    # ------------------------------------------------------------
    # Reason
    # ------------------------------------------------------------

    if "reason" in result:

        print(
            f"  Reason   : "
            f"{result['reason']}"
        )

    # ------------------------------------------------------------
    # Metadata warning
    # ------------------------------------------------------------

    if "metadata_warning" in result:

        warning = result[
            "metadata_warning"
        ]

        if warning:

            print(
                f"  Warning  : "
                f"{warning}"
            )

    # ------------------------------------------------------------
    # Error
    # ------------------------------------------------------------

    if "error" in result:

        print(
            f"  Error    : "
            f"{result['error']}"
        )


# ============================================================
# MAIN BENCHMARK
# ============================================================

def main():

    print("=" * 72)

    print(
        "CUBEMIND AI - STAGE 06.17C-1"
    )

    print(
        "CORRECT DEEP-SOLVER BENCHMARK"
    )

    print(
        "PERSISTENT CORNER PDB REUSE"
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
        f"Scramble lengths  : "
        f"{SCRAMBLE_LENGTHS}"
    )

    print()

    # ============================================================
    # Windows-safe multiprocessing
    # ============================================================

    mp.freeze_support()

    rng = random.Random(
        RANDOM_SEED
    )

    # ============================================================
    # Generate deterministic scrambles
    # ============================================================

    scrambles = []

    for length in SCRAMBLE_LENGTHS:

        scrambles.append(
            generate_scramble(
                rng,
                length,
            )
        )

    total = len(scrambles)

    # ============================================================
    # Start persistent worker
    # ============================================================

    print(
        "Starting persistent solver worker..."
    )

    process, task_queue, result_queue = (
        start_worker()
    )

    try:

        # --------------------------------------------------------
        # Wait for PDB
        # --------------------------------------------------------

        ready = wait_for_worker_ready(
            process,
            result_queue,
        )

        print(
            f"Corner PDB initialization : "
            f"{ready['pdb_time']:.3f}s"
        )

        print(
            "PDB reuse mode             : ENABLED"
        )

        print()

        print("-" * 72)

        # ========================================================
        # Benchmark
        # ========================================================

        results = []

        for index, scramble in enumerate(
            scrambles,
            start=1,
        ):

            result = run_test(
                process,
                task_queue,
                result_queue,
                index,
                scramble,
                TIMEOUT_SECONDS,
            )

            print_result(
                index,
                total,
                scramble,
                result,
            )

            # ====================================================
            # Timeout recovery
            # ====================================================

            if result is None:

                print()

                print(
                    "  Worker exceeded timeout."
                )

                print(
                    "  Restarting worker..."
                )

                process, task_queue, result_queue = (
                    start_worker()
                )

                ready = wait_for_worker_ready(
                    process,
                    result_queue,
                )

                print(
                    f"  New worker ready. "
                    f"PDB init: "
                    f"{ready['pdb_time']:.3f}s"
                )

            results.append(
                result
            )

        # ========================================================
        # SUMMARY COUNTERS
        # ========================================================

        solved = 0
        failed = 0
        timeouts = 0
        errors = 0
        invalid = 0

        solved_nodes = []
        solved_times = []
        solved_lengths = []

        # ========================================================
        # Classify results
        # ========================================================

        for result in results:

            if result is None:

                timeouts += 1

                continue

            status = result["status"]

            if status == STATUS_SOLVED:

                solved += 1

                solved_nodes.append(
                    result["nodes"]
                )

                solved_times.append(
                    result["time"]
                )

                solved_lengths.append(
                    result["solution_length"]
                )

            elif status == STATUS_FAILED:

                failed += 1

            elif status == STATUS_INVALID_RESULT:

                invalid += 1

            elif status == STATUS_ERROR:

                errors += 1

        # ========================================================
        # FINAL REPORT
        # ========================================================

        print()

        print("=" * 72)

        print(
            "STAGE 06.17C-1 FINAL REPORT"
        )

        print("=" * 72)

        print()

        print(
            f"Total tests       : "
            f"{total}"
        )

        print(
            f"Solved            : "
            f"{solved}"
        )

        print(
            f"Failed            : "
            f"{failed}"
        )

        print(
            f"Timeouts          : "
            f"{timeouts}"
        )

        print(
            f"Invalid results   : "
            f"{invalid}"
        )

        print(
            f"Errors            : "
            f"{errors}"
        )

        print()

        # ========================================================
        # Success rate
        # ========================================================

        success_rate = (
            solved
            / total
            * 100
        )

        print(
            f"Success rate      : "
            f"{success_rate:.2f}%"
        )

        # ========================================================
        # Performance statistics
        # ========================================================

        if solved_nodes:

            avg_nodes = (
                sum(solved_nodes)
                / len(solved_nodes)
            )

            max_nodes = max(
                solved_nodes
            )

            avg_time = (
                sum(solved_times)
                / len(solved_times)
            )

            max_time = max(
                solved_times
            )

            avg_length = (
                sum(solved_lengths)
                / len(solved_lengths)
            )

            print()

            print(
                "SOLVED PERFORMANCE"
            )

            print(
                f"Average nodes     : "
                f"{avg_nodes:.2f}"
            )

            print(
                f"Maximum nodes     : "
                f"{max_nodes}"
            )

            print(
                f"Average time      : "
                f"{avg_time:.4f}s"
            )

            print(
                f"Maximum time      : "
                f"{max_time:.4f}s"
            )

            print(
                f"Average solution  : "
                f"{avg_length:.2f} moves"
            )

        # ========================================================
        # Additional classification report
        # ========================================================

        print()

        print(
            "RESULT CLASSIFICATION"
        )

        print(
            f"Solved            : {solved}"
        )

        print(
            f"Failed            : {failed}"
        )

        print(
            f"Timeouts          : {timeouts}"
        )

        print(
            f"Invalid           : {invalid}"
        )

        print(
            f"Errors            : {errors}"
        )

        # ========================================================
        # Stage validation
        # ========================================================

        print()

        print("=" * 72)

        # --------------------------------------------------------
        # VALID
        #
        # At least one genuinely verified solved case is required.
        #
        # No invalid results.
        # No worker/solver errors.
        # --------------------------------------------------------

        if (
            invalid == 0
            and errors == 0
            and solved > 0
        ):

            print(
                "✓ BENCHMARK HARNESS VALID"
            )

            print(
                "✓ PDB reused across normal tests"
            )

            print(
                "✓ Returned solutions independently verified"
            )

            print(
                "✓ Solver result depth sanity checked"
            )

            print(
                "✓ Returned move syntax validated"
            )

            print(
                "✓ Independent verification is "
                "the correctness authority"
            )

            print(
                "STAGE 06.17C-1: VALID"
            )

        # --------------------------------------------------------
        # NOT VALID
        # --------------------------------------------------------

        else:

            print(
                "✗ STAGE 06.17C-1: NOT VALID"
            )

            if invalid > 0:

                print(
                    "  Invalid solver results detected."
                )

            if errors > 0:

                print(
                    "  Solver/worker errors detected."
                )

            if solved == 0:

                print(
                    "  No valid independently "
                    "verified solved cases."
                )

            if solved == 0 and timeouts > 0:

                print(
                    "  All usable tests timed out."
                )

        print("=" * 72)

    finally:

        # ========================================================
        # Clean worker shutdown
        # ========================================================

        if process.is_alive():

            try:

                task_queue.put(None)

            except Exception:

                pass

            process.join(
                timeout=2
            )

        # --------------------------------------------------------
        # Force termination if still alive
        # --------------------------------------------------------

        if process.is_alive():

            process.terminate()

            process.join()


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":

    main()