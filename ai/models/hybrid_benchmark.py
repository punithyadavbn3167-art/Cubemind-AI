
import random
import time

from simulator.cube import Cube
from solver.solver import IDAStarSolver
from solver.moves import VALID_MOVES
from solver.search import copy_cube
from solver.heuristic import stronger_heuristic

from ai.models.hybrid_solver import HybridIDAStarSolver


MAX_DEPTH = 10
NUMBER_OF_TESTS = 20
RANDOM_SEED = 42


def state_key(cube):
    state = cube.get_state()

    return "".join(
        sticker
        for face in ("front", "right", "back", "left", "up", "down")
        for sticker in state[face]
    )


def generate_scrambles(count):

    rng = random.Random(RANDOM_SEED)
    scrambles = []
    seen_states = set()

    while len(scrambles) < count:

        length = rng.randint(3, 7)
        moves = []
        previous_face = None

        for _ in range(length):

            candidates = [
                move for move in VALID_MOVES
                if move[0] != previous_face
            ]

            move = rng.choice(candidates)
            moves.append(move)
            previous_face = move[0]

        scramble = " ".join(moves)

        cube = Cube()
        cube.execute_sequence(scramble)

        key = state_key(cube)

        if key not in seen_states:
            seen_states.add(key)
            scrambles.append(scramble)

    return scrambles


def verify_solution(original_cube, moves):

    verification_cube = copy_cube(original_cube)

    for move in moves:
        verification_cube.move(move)

    return verification_cube.is_solved()


def benchmark():

    print("CUBEMIND AI - CLASSICAL VS BATCH HYBRID")
    print("=" * 65)

    scrambles = generate_scrambles(NUMBER_OF_TESTS)

    classical = IDAStarSolver(max_depth=MAX_DEPTH)
    hybrid = HybridIDAStarSolver(max_depth=MAX_DEPTH)

    print("\nWarming up classical heuristic...")

    warmup_start = time.perf_counter()
    stronger_heuristic(Cube())
    print(
        "Heuristic warm-up:",
        f"{time.perf_counter() - warmup_start:.4f}s"
    )

    classical_results = []
    hybrid_results = []

    for index, scramble in enumerate(scrambles, start=1):

        original_cube = Cube()
        original_cube.execute_sequence(scramble)

        # Classical solver
        start = time.perf_counter()

        classical_result = classical.solve(
            copy_cube(original_cube)
        )

        classical_time = time.perf_counter() - start

        classical_verified = (
            classical_result.solved
            and verify_solution(
                original_cube,
                classical_result.moves
            )
        )

        classical_results.append({
            "verified": classical_verified,
            "nodes": classical_result.nodes_expanded,
            "time": classical_time,
            "length": (
                len(classical_result.moves)
                if classical_verified else None
            )
        })

        # Batch hybrid solver
        start = time.perf_counter()

        hybrid_result = hybrid.solve(
            copy_cube(original_cube)
        )

        hybrid_time = time.perf_counter() - start

        hybrid_verified = (
            hybrid_result["solved"]
            and verify_solution(
                original_cube,
                hybrid_result["moves"]
            )
        )

        hybrid_results.append({
            "verified": hybrid_verified,
            "nodes": hybrid_result["nodes_expanded"],
            "time": hybrid_time,
            "length": (
                len(hybrid_result["moves"])
                if hybrid_verified else None
            ),
            "prediction_calls": hybrid.prediction_calls,
            "prediction_batches": hybrid.prediction_batches
        })

        print(f"\nTEST {index:02d}: {scramble}")

        print(
            f"Classical: verified={classical_verified}, "
            f"nodes={classical_result.nodes_expanded}, "
            f"time={classical_time:.4f}s"
        )

        print(
            f"Batch hybrid: verified={hybrid_verified}, "
            f"nodes={hybrid_result['nodes_expanded']}, "
            f"time={hybrid_time:.4f}s, "
            f"predictions={hybrid.prediction_calls}, "
            f"batches={hybrid.prediction_batches}"
        )

    def summarize(name, results):

        total = len(results)
        verified = sum(r["verified"] for r in results)
        nodes = sum(r["nodes"] for r in results)
        elapsed = sum(r["time"] for r in results)

        lengths = [
            r["length"] for r in results
            if r["verified"]
        ]

        print(f"\n{name}")
        print("-" * 45)
        print(f"Tests:              {total}")
        print(f"Verified solutions: {verified}/{total}")
        print(f"Total nodes:        {nodes}")
        print(f"Average nodes:      {nodes / total:.2f}")
        print(f"Total solve time:   {elapsed:.4f}s")
        print(f"Average solve time: {elapsed / total:.4f}s")
        print(
            "Average solution:  "
            f"{sum(lengths) / len(lengths):.2f} moves"
            if lengths else "Average solution:  N/A"
        )

        return nodes, elapsed

    print("\n\nFINAL BENCHMARK REPORT")
    print("=" * 65)

    classical_nodes, classical_time = summarize(
        "CLASSICAL IDA*", classical_results
    )

    hybrid_nodes, hybrid_time = summarize(
        "BATCH HYBRID IDA*", hybrid_results
    )

    print("\nCOMPARISON")
    print("-" * 45)

    node_reduction = (
        (classical_nodes - hybrid_nodes)
        / classical_nodes * 100
        if classical_nodes else 0
    )

    time_reduction = (
        (classical_time - hybrid_time)
        / classical_time * 100
        if classical_time else 0
    )

    print(f"Node reduction: {node_reduction:.2f}%")
    print(f"Time reduction: {time_reduction:.2f}%")

    total_predictions = sum(
        r["prediction_calls"] for r in hybrid_results
    )

    total_batches = sum(
        r["prediction_batches"] for r in hybrid_results
    )

    print(f"Total ML predictions: {total_predictions}")
    print(f"Total prediction batches: {total_batches}")

    print("\nBenchmark completed.")


if __name__ == "__main__":
    benchmark()
