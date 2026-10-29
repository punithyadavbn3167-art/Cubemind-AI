# ============================================================
# CubeMind AI
# Stage 06.9 - Random Scramble Solver Tests
# ============================================================

from simulator.cube import Cube

from solver.solver import IDAStarSolver

from solver.verifier import verify_solution


# ============================================================
# CONFIGURATION
# ============================================================

RANDOM_TESTS = 50

SCRAMBLE_LENGTH = 5

MAX_DEPTH = 10


# ============================================================
# SINGLE RANDOM TEST
# ============================================================

def run_random_test(test_number):

    cube = Cube()

    # Generate and apply random scramble
    scramble = cube.scramble(
        SCRAMBLE_LENGTH
    )

    # Scramble must actually change the cube
    assert not cube.is_solved()

    # Save original scrambled state
    scrambled_state = cube.get_state()

    # Create solver
    solver = IDAStarSolver(
        max_depth=MAX_DEPTH
    )

    # Solve
    result = solver.solve(
        cube
    )

    # Solver must find a solution
    assert result.solved

    # Solver must return moves
    assert len(
        result.moves
    ) > 0

    # Solver must not modify input cube
    assert (
        cube.get_state()
        == scrambled_state
    )

    # Independently verify solution
    assert verify_solution(
        cube,
        result.moves
    )

    # Apply solution to a separate cube
    solved_cube = Cube()

    solved_cube.set_state(
        scrambled_state
    )

    solved_cube.execute_sequence(
        result.solution
    )

    # Final cube must be solved
    assert solved_cube.is_solved()

    print(
        f"✓ Random Test {test_number:02d} "
        f"| Scramble: {scramble} "
        f"| Solution: {result.solution} "
        f"| Moves: {result.move_count}"
    )

    return result


# ============================================================
# TEST 1
# RANDOM SCRAMBLES
# ============================================================

def test_random_scrambles():

    results = []

    for test_number in range(
        1,
        RANDOM_TESTS + 1
    ):

        result = run_random_test(
            test_number
        )

        results.append(
            result
        )

    assert len(results) == RANDOM_TESTS

    print()
    print(
        f"✓ {RANDOM_TESTS} random scrambles solved"
    )


# ============================================================
# TEST 2
# SOLUTION QUALITY
# ============================================================

def test_solution_depth():

    for _ in range(10):

        cube = Cube()

        scramble = cube.scramble(
            SCRAMBLE_LENGTH
        )

        solver = IDAStarSolver(
            max_depth=MAX_DEPTH
        )

        result = solver.solve(
            cube
        )

        assert result.solved

        assert (
            result.move_count
            <= MAX_DEPTH
        )

        assert (
            result.move_count
            > 0
        )

        print(
            f"✓ Depth test | "
            f"{scramble} → "
            f"{result.move_count} moves"
        )


# ============================================================
# TEST 3
# DIFFERENT SCRAMBLE LENGTHS
# ============================================================

def test_different_lengths():

    lengths = [
        1,
        2,
        3,
        4,
        5
    ]

    for length in lengths:

        for _ in range(5):

            cube = Cube()

            scramble = cube.scramble(
                length
            )

            solver = IDAStarSolver(
                max_depth=MAX_DEPTH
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
                f"✓ Length {length} "
                f"| {scramble} "
                f"→ {result.move_count} moves"
            )


# ============================================================
# TEST 4
# RANDOM SOLUTION VERIFICATION
# ============================================================

def test_random_solution_verification():

    for _ in range(10):

        cube = Cube()

        cube.scramble(
            SCRAMBLE_LENGTH
        )

        solver = IDAStarSolver(
            max_depth=MAX_DEPTH
        )

        result = solver.solve(
            cube
        )

        assert result.solved

        # Correct solution
        assert verify_solution(
            cube,
            result.moves
        )

        # Wrong solution should normally fail
        if result.moves[0] != "U":
            wrong_solution = ["U"]
        else:
            wrong_solution = ["R"]

        assert not verify_solution(
            cube,
            wrong_solution
        )

    print(
        "✓ Random solution verification passed"
    )


# ============================================================
# TEST 5
# REPEATED RANDOM TEST
# ============================================================

def test_repeated_random_runs():

    for run in range(1, 6):

        cube = Cube()

        scramble = cube.scramble(
            5
        )

        original_state = (
            cube.get_state()
        )

        solver = IDAStarSolver(
            max_depth=MAX_DEPTH
        )

        result = solver.solve(
            cube
        )

        assert result.solved

        assert (
            cube.get_state()
            == original_state
        )

        assert verify_solution(
            cube,
            result.moves
        )

        print(
            f"✓ Repeated Run {run} "
            f"| {scramble} "
            f"| solved"
        )


# ============================================================
# TEST 6
# MOVE COUNT CONSISTENCY
# ============================================================

def test_move_count_consistency():

    for _ in range(10):

        cube = Cube()

        cube.scramble(
            SCRAMBLE_LENGTH
        )

        solver = IDAStarSolver(
            max_depth=MAX_DEPTH
        )

        result = solver.solve(
            cube
        )

        assert result.solved

        assert (
            result.move_count
            == len(result.moves)
        )

        assert (
            result.solution
            == " ".join(result.moves)
        )

    print(
        "✓ Move count consistency passed"
    )


# ============================================================
# TEST 7
# NODE COUNT
# ============================================================

def test_node_count():

    for _ in range(10):

        cube = Cube()

        cube.scramble(
            SCRAMBLE_LENGTH
        )

        solver = IDAStarSolver(
            max_depth=MAX_DEPTH
        )

        result = solver.solve(
            cube
        )

        assert result.solved

        assert (
            result.nodes_expanded
            > 0
        )

    print(
        "✓ Node expansion tracking passed"
    )


# ============================================================
# TEST 8
# SOLVED CUBE RANDOM CHECK
# ============================================================

def test_reset_after_random():

    cube = Cube()

    cube.scramble(
        SCRAMBLE_LENGTH
    )

    assert not cube.is_solved()

    cube.reset()

    assert cube.is_solved()

    print(
        "✓ Random scramble reset passed"
    )


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    print("=" * 60)

    print(
        "CUBEMIND AI - STAGE 06.9"
    )

    print(
        "RANDOM SCRAMBLE SOLVER TEST"
    )

    print("=" * 60)

    print()

    print(
        f"Random tests     : {RANDOM_TESTS}"
    )

    print(
        f"Scramble length  : {SCRAMBLE_LENGTH}"
    )

    print(
        f"Maximum depth    : {MAX_DEPTH}"
    )

    print()

    # Run tests

    test_random_scrambles()

    print()

    test_solution_depth()

    print()

    test_different_lengths()

    print()

    test_random_solution_verification()

    print()

    test_repeated_random_runs()

    print()

    test_move_count_consistency()

    print()

    test_node_count()

    print()

    test_reset_after_random()

    print()

    print("=" * 60)

    print(
        "✓ ALL RANDOM SCRAMBLE TESTS PASSED"
    )

    print(
        "STAGE 06.9: VALID"
    )

    print("=" * 60)