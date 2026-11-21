
# ============================================================
# CubeMind AI
# Part 07.13.5.8.6 - Full Paired Solver Benchmark
#
# Classical IDA* vs Batch Hybrid IDA*
#
# Features:
# 1. Persistent multiprocessing workers
# 2. Hard per-run timeout
# 3. Independent solution verification
# 4. Three repetitions per state
# 5. Alternating solver order
# 6. Incremental CSV checkpointing
# 7. Recovery and resume support
# 8. Duplicate-run prevention
# 9. Separate smoke-test and full outputs
# ============================================================

import csv
import json
import time
import statistics
import multiprocessing as mp

from pathlib import Path
from datetime import datetime


# ============================================================
# CONFIGURATION
# ============================================================

SMOKE_TEST = False

MAX_DEPTH = 10

TIMEOUT_SECONDS = 10

STARTUP_TIMEOUT_SECONDS = 300

REPETITIONS = 1 if SMOKE_TEST else 3

MAX_SAMPLES = 2 if SMOKE_TEST else None

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RESULTS_DIR = (
    PROJECT_ROOT
    / "data"
    / "ml"
    / "benchmark_results"
)

PILOT_INPUT_CSV = (
    RESULTS_DIR
    / "adaptive_selection_dataset_expanded_pilot.csv"
)

FULL_INPUT_CSV = (
    RESULTS_DIR
    / "adaptive_selection_dataset_expanded_full.csv"
)

if SMOKE_TEST:

    INPUT_CSV = PILOT_INPUT_CSV
    OUTPUT_SUFFIX = "smoke_test"

else:

    INPUT_CSV = FULL_INPUT_CSV
    OUTPUT_SUFFIX = "full"


OUTPUT_CSV = (
    RESULTS_DIR
    / f"adaptive_dataset_benchmark_{OUTPUT_SUFFIX}.csv"
)

OUTPUT_JSON = (
    RESULTS_DIR
    / f"adaptive_dataset_benchmark_{OUTPUT_SUFFIX}.json"
)

# Recovery files are specifically for the full benchmark.
RECOVERY_CSV = (
    RESULTS_DIR
    / "adaptive_dataset_benchmark_full_recovery.csv"
)

RESUME_CSV = (
    RESULTS_DIR
    / "adaptive_dataset_benchmark_full_resume.csv"
)


# ============================================================
# CONSTANTS
# ============================================================

FACE_ORDER = (
    "front",
    "right",
    "back",
    "left",
    "up",
    "down"
)

VALID_SOLVERS = {
    "classical_ida_star",
    "batch_hybrid_ida_star"
}

VALID_STATUSES = {
    "verified_solved",
    "depth_limit",
    "timeout",
    "verification_failed",
    "error"
}


# ============================================================
# STATE REPRESENTATION
# ============================================================

def state_to_cube(state_key):

    from simulator.cube import Cube

    if len(state_key) != 54:

        raise ValueError(
            f"Expected 54 stickers, received {len(state_key)}"
        )

    state = {}

    for index, face in enumerate(FACE_ORDER):

        start = index * 9
        end = start + 9

        state[face] = list(state_key[start:end])

    cube = Cube()
    cube.set_state(state)

    return cube


def get_state_key(cube):

    state = cube.get_state()

    return "".join(
        sticker
        for face in FACE_ORDER
        for sticker in state[face]
    )


# ============================================================
# WORKER PROCESS
# ============================================================

def solver_worker(connection, solver_name):

    """
    One persistent worker per solver.

    Model loading and PDB initialization happen
    before benchmark measurements.

    Each benchmark job measures solver.solve()
    only. Independent verification happens
    in the parent process.
    """

    try:

        from simulator.cube import Cube

        from solver.heuristic_components import get_corner_pdb

        from solver.heuristic import stronger_heuristic

        from solver.solver import IDAStarSolver

        from ai.models.hybrid_solver import (
            HybridIDAStarSolver
        )

        # Initialize heuristic database.
        get_corner_pdb()

        # Initialize selected solver.
        if solver_name == "classical_ida_star":

            solver = IDAStarSolver(
                max_depth=MAX_DEPTH
            )

        elif solver_name == "batch_hybrid_ida_star":

            solver = HybridIDAStarSolver(
                max_depth=MAX_DEPTH,
                batch_inference=True
            )

        else:

            raise ValueError(
                f"Unknown solver: {solver_name}"
            )

        # Warm up heuristic outside measurements.
        stronger_heuristic(Cube())

        connection.send({
            "type": "READY",
            "solver": solver_name
        })

    except Exception as error:

        connection.send({
            "type": "INIT_ERROR",
            "error": repr(error)
        })

        connection.close()
        return

    # ========================================================
    # WORKER JOB LOOP
    # ========================================================

    while True:

        try:
            job = connection.recv()

        except EOFError:
            break

        if job is None:
            break

        try:

            cube = state_to_cube(job["state"])

            start = time.perf_counter()

            result = solver.solve(cube)

            elapsed = time.perf_counter() - start

            if solver_name == "classical_ida_star":

                solved = bool(result.solved)

                moves = (
                    list(result.moves)
                    if solved
                    else []
                )

                nodes = result.nodes_expanded

                ml_predictions = 0
                inference_batches = 0

            else:

                solved = bool(result["solved"])

                moves = (
                    list(result["moves"])
                    if solved
                    else []
                )

                nodes = result["nodes_expanded"]

                ml_predictions = solver.prediction_calls

                inference_batches = solver.prediction_batches

            response = {
                "type": "RESULT",
                "solved": solved,
                "moves": moves,
                "nodes": nodes,
                "time_seconds": elapsed,
                "ml_predictions": ml_predictions,
                "inference_batches": inference_batches,
                "error": ""
            }

            connection.send(response)

        except Exception as error:

            response = {
                "type": "RESULT",
                "solved": False,
                "moves": [],
                "nodes": getattr(
                    solver,
                    "nodes_expanded",
                    None
                ),
                "time_seconds": None,
                "ml_predictions": getattr(
                    solver,
                    "prediction_calls",
                    0
                ),
                "inference_batches": getattr(
                    solver,
                    "prediction_batches",
                    0
                ),
                "error": repr(error)
            }

            try:
                connection.send(response)

            except Exception:
                break

    connection.close()


# ============================================================
# WORKER CONTROLLER
# ============================================================

class SolverWorker:

    def __init__(self, solver_name, context):

        self.solver_name = solver_name
        self.context = context

        self.process = None
        self.connection = None

        self.start()

    def start(self):

        self.stop()

        parent_connection, child_connection = (
            self.context.Pipe()
        )

        process = self.context.Process(
            target=solver_worker,
            args=(
                child_connection,
                self.solver_name
            )
        )

        process.start()
        child_connection.close()

        self.process = process
        self.connection = parent_connection

        ready = self.connection.poll(
            STARTUP_TIMEOUT_SECONDS
        )

        if not ready:

            self.stop()

            raise TimeoutError(
                f"Worker startup timeout: {self.solver_name}"
            )

        message = self.connection.recv()

        if message["type"] != "READY":

            error = message.get(
                "error",
                "Unknown worker initialization error"
            )

            self.stop()

            raise RuntimeError(
                f"Worker initialization failed: "
                f"{self.solver_name}: {error}"
            )

        print(
            f"Worker READY: {self.solver_name}"
        )

    def stop(self):

        if self.connection is not None:

            try:
                self.connection.close()

            except Exception:
                pass

            self.connection = None

        if self.process is not None:

            if self.process.is_alive():

                self.process.terminate()
                self.process.join(timeout=5)

            if self.process.is_alive():

                self.process.kill()
                self.process.join(timeout=5)

            self.process = None

    def ensure_started(self):

        if (
            self.process is None
            or not self.process.is_alive()
        ):

            print(
                f"Restarting worker: {self.solver_name}"
            )

            self.start()

    def run(self, state_key):

        self.ensure_started()

        job = {
            "state": state_key
        }

        wall_start = time.perf_counter()

        try:

            self.connection.send(job)

            received = self.connection.poll(
                TIMEOUT_SECONDS
            )

            wall_elapsed = (
                time.perf_counter() - wall_start
            )

            if not received:

                self.stop()

                return {
                    "status": "timeout",
                    "solved": False,
                    "verified": False,
                    "moves": [],
                    "nodes": None,
                    "time_seconds": None,
                    "wall_time_seconds": wall_elapsed,
                    "ml_predictions": None,
                    "inference_batches": None,
                    "error": (
                        f"Exceeded {TIMEOUT_SECONDS}-second "
                        "wall-clock limit"
                    )
                }

            response = self.connection.recv()

            if response["type"] != "RESULT":

                raise RuntimeError(
                    "Unexpected worker response"
                )

            if response["error"]:

                return {
                    "status": "error",
                    "solved": False,
                    "verified": False,
                    "moves": [],
                    "nodes": response["nodes"],
                    "time_seconds": response["time_seconds"],
                    "wall_time_seconds": wall_elapsed,
                    "ml_predictions": response["ml_predictions"],
                    "inference_batches": response["inference_batches"],
                    "error": response["error"]
                }

            return {
                "status": (
                    "completed"
                    if response["solved"]
                    else "depth_limit"
                ),
                "solved": response["solved"],
                "verified": False,
                "moves": response["moves"],
                "nodes": response["nodes"],
                "time_seconds": response["time_seconds"],
                "wall_time_seconds": wall_elapsed,
                "ml_predictions": response["ml_predictions"],
                "inference_batches": response["inference_batches"],
                "error": ""
            }

        except Exception as error:

            self.stop()

            return {
                "status": "error",
                "solved": False,
                "verified": False,
                "moves": [],
                "nodes": None,
                "time_seconds": None,
                "wall_time_seconds": (
                    time.perf_counter() - wall_start
                ),
                "ml_predictions": None,
                "inference_batches": None,
                "error": repr(error)
            }


# ============================================================
# LOAD DATASET
# ============================================================

def load_samples():

    if not INPUT_CSV.exists():

        raise FileNotFoundError(
            f"Dataset not found: {INPUT_CSV}"
        )

    with open(
        INPUT_CSV,
        "r",
        newline="",
        encoding="utf-8"
    ) as file:

        samples = list(
            csv.DictReader(file)
        )

    if not samples:

        raise ValueError(
            "Input dataset is empty."
        )

    required_columns = {
        "sample_id",
        "group",
        "scramble",
        "scramble_length",
        "state"
    }

    missing = (
        required_columns
        - set(samples[0].keys())
    )

    if missing:

        raise ValueError(
            f"Missing dataset columns: {sorted(missing)}"
        )

    states = [
        sample["state"]
        for sample in samples
    ]

    if len(states) != len(set(states)):

        raise ValueError(
            "Duplicate states detected in input dataset."
        )

    sample_ids = [
        str(sample["sample_id"])
        for sample in samples
    ]

    if len(sample_ids) != len(set(sample_ids)):

        raise ValueError(
            "Duplicate sample IDs detected."
        )

    for sample in samples:

        if sample["group"] not in ("A", "B", "C", "D"):

            raise ValueError(
                f"Invalid group: {sample['group']}"
            )

        if len(sample["state"]) != 54:

            raise ValueError(
                f"Invalid state length: {sample['sample_id']}"
            )

    if MAX_SAMPLES is not None:
        samples = samples[:MAX_SAMPLES]

    return samples


# ============================================================
# INDEPENDENT VERIFICATION
# ============================================================

def verify_worker_result(sample, result):

    from ai.models.hybrid_solver import verify_solution

    if not result["solved"]:
        return result

    try:

        original_cube = state_to_cube(
            sample["state"]
        )

        verified = verify_solution(
            original_cube,
            result["moves"]
        )

        result["verified"] = bool(verified)

        if verified:

            result["status"] = "verified_solved"

        else:

            result["status"] = "verification_failed"

            result["error"] = (
                "Solver returned a solution that failed "
                "independent replay verification."
            )

    except Exception as error:

        result["verified"] = False
        result["status"] = "verification_failed"
        result["error"] = repr(error)

    return result


# ============================================================
# BUILD BENCHMARK RECORD
# ============================================================

def make_record(sample, solver_name, repetition, result):

    moves = result["moves"]

    return {
        "sample_id": sample["sample_id"],
        "group": sample["group"],
        "scramble_length": sample["scramble_length"],
        "scramble": sample["scramble"],
        "state": sample["state"],
        "repetition": repetition,
        "solver": solver_name,
        "status": result["status"],
        "solved": result["solved"],
        "verified": result["verified"],
        "solution": " ".join(moves),
        "solution_length": (
            len(moves)
            if result["solved"]
            else None
        ),
        "nodes": result["nodes"],
        "time_seconds": result["time_seconds"],
        "wall_time_seconds": result["wall_time_seconds"],
        "ml_predictions": result["ml_predictions"],
        "inference_batches": result["inference_batches"],
        "error": result["error"]
    }


# ============================================================
# CSV CHECKPOINT WRITING
# ============================================================

def write_csv_safely(path, records):

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    temporary_path = path.with_name(
        f"{path.stem}_{timestamp}.tmp"
    )

    fieldnames = list(records[0].keys())

    try:

        with open(
            temporary_path,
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

            file.flush()

        temporary_path.replace(path)

    except Exception:

        if temporary_path.exists():
            temporary_path.unlink()

        raise


# ============================================================
# RECOVERY LOADER
# ============================================================

def load_checkpoint_records(samples):

    # Smoke tests must not load full benchmark recovery data.
    if SMOKE_TEST:
        return []

    checkpoint_candidates = [
        path
        for path in [
            RECOVERY_CSV,
            RESUME_CSV,
            *RESULTS_DIR.glob(
                "adaptive_dataset_benchmark_full_resume_*.csv"
            )
        ]
        if path.exists()
    ]

    if not checkpoint_candidates:

        raise FileNotFoundError(
            "No recovery or resume checkpoint found."
        )

    source_csv = max(
        checkpoint_candidates,
        key=lambda path: path.stat().st_mtime
    )

    print(
        "Loading checkpoint:",
        source_csv.name
    )

    expected_samples = {
        str(sample["sample_id"]): sample["state"]
        for sample in samples
    }

    records = []
    seen_keys = set()

    integer_fields = {
        "scramble_length",
        "repetition",
        "solution_length",
        "nodes",
        "ml_predictions",
        "inference_batches"
    }

    float_fields = {
        "time_seconds",
        "wall_time_seconds"
    }

    boolean_fields = {
        "solved",
        "verified"
    }

    with open(
        source_csv,
        "r",
        newline="",
        encoding="utf-8"
    ) as file:

        reader = csv.DictReader(file)

        required_fields = {
            "sample_id",
            "state",
            "repetition",
            "solver",
            "status",
            "solved",
            "verified"
        }

        if not required_fields.issubset(
            set(reader.fieldnames or [])
        ):

            raise ValueError(
                "Checkpoint CSV is missing required columns."
            )

        for row in reader:

            sample_id = str(row["sample_id"])

            if sample_id not in expected_samples:

                raise ValueError(
                    f"Unknown sample in recovery CSV: {sample_id}"
                )

            if row["state"] != expected_samples[sample_id]:

                raise ValueError(
                    f"State mismatch for sample {sample_id}"
                )

            record = dict(row)

            for field in integer_fields:

                value = record.get(field)

                record[field] = (
                    int(value)
                    if value not in (None, "")
                    else None
                )

            for field in float_fields:

                value = record.get(field)

                record[field] = (
                    float(value)
                    if value not in (None, "")
                    else None
                )

            for field in boolean_fields:

                value = str(
                    record[field]
                ).strip().lower()

                if value not in ("true", "false"):

                    raise ValueError(
                        f"Invalid boolean {field}: {value}"
                    )

                record[field] = value == "true"

            if record["solver"] not in VALID_SOLVERS:

                raise ValueError(
                    f"Unexpected solver: {record['solver']}"
                )

            if record["repetition"] not in range(
                1,
                REPETITIONS + 1
            ):

                raise ValueError(
                    f"Invalid repetition: {record['repetition']}"
                )

            if record["status"] not in VALID_STATUSES:

                raise ValueError(
                    f"Unexpected status: {record['status']}"
                )

            key = (
                sample_id,
                record["repetition"],
                record["solver"]
            )

            if key in seen_keys:

                raise ValueError(
                    f"Duplicate recovered run: {key}"
                )

            seen_keys.add(key)
            records.append(record)

    if len(records) > len(samples) * REPETITIONS * 2:

        raise ValueError(
            "Checkpoint contains more records than expected."
        )

    print(
        f"Recovered completed solver runs: {len(records)}"
    )

    return records


# ============================================================
# SAVE CSV CHECKPOINT
# ============================================================

def save_csv_checkpoint(records):

    if not records:
        return

    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    try:

        write_csv_safely(
            RESUME_CSV,
            records
        )

    except PermissionError:

        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S_%f"
        )

        fallback_path = RESULTS_DIR / (
            f"adaptive_dataset_benchmark_full_resume_"
            f"{timestamp}.csv"
        )

        write_csv_safely(
            fallback_path,
            records
        )

        print(
            "WARNING: Resume file was locked. "
            f"Saved fallback: {fallback_path.name}"
        )

    try:

        write_csv_safely(
            OUTPUT_CSV,
            records
        )

    except PermissionError:

        print(
            "WARNING: Main CSV is locked. "
            "Resume checkpoint remains the recovery source."
        )


# ============================================================
# SUMMARY
# ============================================================

def safe_mean(values):

    return (
        statistics.mean(values)
        if values else None
    )


def safe_median(values):

    return (
        statistics.median(values)
        if values else None
    )


def safe_stdev(values):

    return (
        statistics.stdev(values)
        if len(values) > 1
        else 0.0
    )


def summarize_solver(solver_name, records):

    selected = [
        row for row in records
        if row["solver"] == solver_name
    ]

    total = len(selected)

    verified = sum(
        row["status"] == "verified_solved"
        for row in selected
    )

    timeouts = sum(
        row["status"] == "timeout"
        for row in selected
    )

    errors = sum(
        row["status"] == "error"
        for row in selected
    )

    verification_failures = sum(
        row["status"] == "verification_failed"
        for row in selected
    )

    depth_limit = sum(
        row["status"] == "depth_limit"
        for row in selected
    )

    valid_nodes = [
        row["nodes"]
        for row in selected
        if row["nodes"] is not None
    ]

    valid_times = [
        row["time_seconds"]
        for row in selected
        if row["time_seconds"] is not None
    ]

    valid_lengths = [
        row["solution_length"]
        for row in selected
        if row["status"] == "verified_solved"
        and row["solution_length"] is not None
    ]

    return {
        "solver": solver_name,
        "total_runs": total,
        "verified_solved": verified,
        "depth_limit": depth_limit,
        "timeouts": timeouts,
        "errors": errors,
        "verification_failures": verification_failures,
        "verified_success_rate": (
            verified / total
            if total else None
        ),
        "mean_nodes": safe_mean(valid_nodes),
        "median_nodes": safe_median(valid_nodes),
        "nodes_std": safe_stdev(valid_nodes),
        "mean_runtime_seconds": safe_mean(valid_times),
        "median_runtime_seconds": safe_median(valid_times),
        "runtime_std_seconds": safe_stdev(valid_times),
        "mean_solution_length": safe_mean(valid_lengths)
    }


# ============================================================
# FINAL JSON REPORT
# ============================================================

def save_json_report(samples, records, summaries):

    report = {
        "project": "CubeMind AI",
        "part": "07.13.5.8.6",
        "experiment": (
            "paired_solver_smoke_test"
            if SMOKE_TEST
            else "paired_solver_full_benchmark"
        ),
        "created_at": datetime.now().isoformat(),
        "configuration": {
            "smoke_test": SMOKE_TEST,
            "max_depth": MAX_DEPTH,
            "timeout_seconds": TIMEOUT_SECONDS,
            "repetitions": REPETITIONS,
            "number_of_states": len(samples),
            "total_solver_runs": len(records),
            "input_csv": str(INPUT_CSV),
            "solver_order": "alternating",
            "worker_architecture": "persistent multiprocessing"
        },
        "summaries": summaries,
        "results": records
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


# ============================================================
# MAIN BENCHMARK
# ============================================================

def main():

    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    print("=" * 75)

    print(
        "CUBEMIND AI - "
        "PAIRED SOLVER BENCHMARK"
    )

    print("=" * 75)

    print("Smoke test:", SMOKE_TEST)
    print("Input:", INPUT_CSV.name)
    print("Maximum depth:", MAX_DEPTH)
    print("Timeout per run:", TIMEOUT_SECONDS)
    print("Repetitions:", REPETITIONS)

    print()

    samples = load_samples()

    expected_runs = (
        len(samples)
        * REPETITIONS
        * 2
    )

    print("States:", len(samples))
    print("Expected solver runs:", expected_runs)

    # --------------------------------------------------------
    # LOAD EXISTING CHECKPOINT
    # --------------------------------------------------------

    all_records = load_checkpoint_records(samples)

    completed_keys = {
        (
            str(row["sample_id"]),
            int(row["repetition"]),
            row["solver"]
        )
        for row in all_records
    }

    if len(completed_keys) != len(all_records):

        raise ValueError(
            "Duplicate completed run keys detected."
        )

    if len(completed_keys) > expected_runs:

        raise ValueError(
            "Checkpoint contains more runs than expected."
        )

    print(
        "Previously completed runs:",
        len(completed_keys)
    )

    print(
        "Remaining runs:",
        expected_runs - len(completed_keys)
    )

    # --------------------------------------------------------
    # START WORKERS
    # --------------------------------------------------------

    context = mp.get_context("spawn")

    workers = {}

    try:

        workers["classical_ida_star"] = SolverWorker(
            "classical_ida_star",
            context
        )

        workers["batch_hybrid_ida_star"] = SolverWorker(
            "batch_hybrid_ida_star",
            context
        )

        # ----------------------------------------------------
        # BENCHMARK LOOP
        # ----------------------------------------------------

        for sample_index, sample in enumerate(samples):

            print()
            print("-" * 75)

            print(
                f"STATE {sample_index + 1}/{len(samples)} "
                f"| ID {sample['sample_id']} "
                f"| GROUP {sample['group']} "
                f"| SCRAMBLE LENGTH {sample['scramble_length']}"
            )

            reconstructed = state_to_cube(
                sample["state"]
            )

            if get_state_key(reconstructed) != sample["state"]:

                raise ValueError(
                    f"State reconstruction failed: "
                    f"{sample['sample_id']}"
                )

            for repetition in range(1, REPETITIONS + 1):

                if (sample_index + repetition) % 2 == 0:

                    solver_order = [
                        "classical_ida_star",
                        "batch_hybrid_ida_star"
                    ]

                else:

                    solver_order = [
                        "batch_hybrid_ida_star",
                        "classical_ida_star"
                    ]

                print()
                print(
                    f"Repetition {repetition}/{REPETITIONS}"
                )

                for solver_name in solver_order:

                    run_key = (
                        str(sample["sample_id"]),
                        repetition,
                        solver_name
                    )

                    if run_key in completed_keys:

                        print(
                            f"  SKIPPING completed run: "
                            f"{solver_name}"
                        )

                        continue

                    worker = workers[solver_name]

                    result = worker.run(
                        sample["state"]
                    )

                    result = verify_worker_result(
                        sample,
                        result
                    )

                    record = make_record(
                        sample,
                        solver_name,
                        repetition,
                        result
                    )

                    all_records.append(record)

                    completed_keys.add(run_key)

                    # Save after every solver run.
                    save_csv_checkpoint(
                        all_records
                    )

                    print(
                        f"  {solver_name} "
                        f"| status={result['status']} "
                        f"| verified={result['verified']} "
                        f"| nodes={result['nodes']} "
                        f"| time={result['time_seconds']} "
                        f"| error={result['error']}"
                    )

        # ----------------------------------------------------
        # CHECK COMPLETION
        # ----------------------------------------------------

        if len(completed_keys) != expected_runs:

            raise RuntimeError(
                f"Benchmark incomplete: "
                f"{len(completed_keys)}/{expected_runs} runs."
            )

        # ----------------------------------------------------
        # FINAL SUMMARIES
        # ----------------------------------------------------

        summaries = [
            summarize_solver(
                "classical_ida_star",
                all_records
            ),
            summarize_solver(
                "batch_hybrid_ida_star",
                all_records
            )
        ]

        save_json_report(
            samples,
            all_records,
            summaries
        )

        print()
        print("=" * 75)
        print("BENCHMARK SUMMARY")
        print("=" * 75)

        for summary in summaries:

            print()
            print(summary["solver"])
            print("-" * 50)

            for key, value in summary.items():

                if key != "solver":
                    print(f"{key}: {value}")

        print()
        print("CSV:", OUTPUT_CSV)
        print("JSON:", OUTPUT_JSON)

        print()
        print("IMPORTANT INTERPRETATION")

        print(
            "- verified_solved means independent verification passed."
        )

        print(
            "- depth_limit means no solution was found "
            "within the configured search depth."
        )

        print(
            "- timeout means the worker exceeded the wall-clock limit."
        )

        print(
            "- A timeout is not evidence that the state is unsolvable."
        )

    finally:

        for worker in workers.values():
            worker.stop()


if __name__ == "__main__":

    mp.freeze_support()
    main()
