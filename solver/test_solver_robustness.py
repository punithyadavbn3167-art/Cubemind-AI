# ============================================================
# CubeMind AI
# Stage 06.12 - Solver Robustness Tests
# ============================================================

from simulator.cube import Cube

from solver.solver import IDAStarSolver

from solver.moves import (
    VALID_MOVES,
    is_valid_move,
    parse_sequence
)

from solver.verifier import (
    verify_solution
)


# ============================================================
# TEST COUNTER
# ============================================================

TESTS_PASSED = 0


def passed(message):

    global TESTS_PASSED

    TESTS_PASSED += 1

    print(
        f"✓ {message}"
    )


# ============================================================
# TEST 1
# SOLVED CUBE
# ============================================================

def test_solved_cube():

    cube = Cube()

    solver = IDAStarSolver(
        max_depth=5
    )

    result = solver.solve(
        cube
    )

    assert result.solved

    assert result.moves == []

    assert result.move_count == 0

    assert result.nodes_expanded == 0

    passed(
        "Test 1 - Solved cube"
    )


# ============================================================
# TEST 2
# ONE MOVE
# ============================================================

def test_one_move():

    cube = Cube()

    cube.move("R")

    assert not cube.is_solved()

    solver = IDAStarSolver(
        max_depth=5
    )

    result = solver.solve(
        cube
    )

    assert result.solved

    assert result.move_count == 1

    assert verify_solution(
        cube,
        result.moves
    )

    passed(
        "Test 2 - One-move scramble"
    )


# ============================================================
# TEST 3
# TWO MOVES
# ============================================================

def test_two_moves():

    cube = Cube()

    cube.execute_sequence(
        "R U"
    )

    assert not cube.is_solved()

    solver = IDAStarSolver(
        max_depth=5
    )

    result = solver.solve(
        cube
    )

    assert result.solved

    assert result.move_count <= 5

    assert verify_solution(
        cube,
        result.moves
    )

    passed(
        "Test 3 - Two-move scramble"
    )


# ============================================================
# TEST 4
# THREE MOVES
# ============================================================

def test_three_moves():

    cube = Cube()

    cube.execute_sequence(
        "R U F"
    )

    assert not cube.is_solved()

    solver = IDAStarSolver(
        max_depth=6
    )

    result = solver.solve(
        cube
    )

    assert result.solved

    assert result.move_count <= 6

    assert verify_solution(
        cube,
        result.moves
    )

    passed(
        "Test 4 - Three-move scramble"
    )


# ============================================================
# TEST 5
# PRIME MOVE
# ============================================================

def test_prime_move():

    cube = Cube()

    cube.move("R'")

    solver = IDAStarSolver(
        max_depth=5
    )

    result = solver.solve(
        cube
    )

    assert result.solved

    assert verify_solution(
        cube,
        result.moves
    )

    passed(
        "Test 5 - Prime move"
    )


# ============================================================
# TEST 6
# DOUBLE MOVE
# ============================================================

def test_double_move():

    cube = Cube()

    cube.move("F2")

    solver = IDAStarSolver(
        max_depth=5
    )

    result = solver.solve(
        cube
    )

    assert result.solved

    assert verify_solution(
        cube,
        result.moves
    )

    passed(
        "Test 6 - Double move"
    )


# ============================================================
# TEST 7
# DIFFERENT FACES
# ============================================================

def test_different_faces():

    scrambles = [
        "U",
        "D",
        "R",
        "L",
        "F",
        "B"
    ]

    for scramble in scrambles:

        cube = Cube()

        cube.move(
            scramble
        )

        solver = IDAStarSolver(
            max_depth=5
        )

        result = solver.solve(
            cube
        )

        assert result.solved

        assert verify_solution(
            cube,
            result.moves
        )

    passed(
        "Test 7 - All six faces"
    )


# ============================================================
# TEST 8
# PRIME MOVES ALL FACES
# ============================================================

def test_prime_moves_all_faces():

    scrambles = [
        "U'",
        "D'",
        "R'",
        "L'",
        "F'",
        "B'"
    ]

    for scramble in scrambles:

        cube = Cube()

        cube.move(
            scramble
        )

        solver = IDAStarSolver(
            max_depth=5
        )

        result = solver.solve(
            cube
        )

        assert result.solved

        assert verify_solution(
            cube,
            result.moves
        )

    passed(
        "Test 8 - Prime moves on all faces"
    )


# ============================================================
# TEST 9
# DOUBLE MOVES ALL FACES
# ============================================================

def test_double_moves_all_faces():

    scrambles = [
        "U2",
        "D2",
        "R2",
        "L2",
        "F2",
        "B2"
    ]

    for scramble in scrambles:

        cube = Cube()

        cube.move(
            scramble
        )

        solver = IDAStarSolver(
            max_depth=5
        )

        result = solver.solve(
            cube
        )

        assert result.solved

        assert verify_solution(
            cube,
            result.moves
        )

    passed(
        "Test 9 - Double moves on all faces"
    )


# ============================================================
# TEST 10
# VALID MOVE OUTPUT
# ============================================================

def test_valid_solution_moves():

    cube = Cube()

    cube.execute_sequence(
        "R U F"
    )

    solver = IDAStarSolver(
        max_depth=6
    )

    result = solver.solve(
        cube
    )

    assert result.solved

    for move in result.moves:

        assert is_valid_move(
            move
        )

        assert move in VALID_MOVES

    passed(
        "Test 10 - Solution moves valid"
    )


# ============================================================
# TEST 11
# INPUT PROTECTION
# ============================================================

def test_input_protection():

    cube = Cube()

    cube.execute_sequence(
        "R U F"
    )

    original = cube.get_state()

    solver = IDAStarSolver(
        max_depth=6
    )

    result = solver.solve(
        cube
    )

    assert result.solved

    assert cube.get_state() == original

    passed(
        "Test 11 - Solver input protection"
    )


# ============================================================
# TEST 12
# REPEATED SOLVER RUNS
# ============================================================

def test_repeated_runs():

    scramble = "R U"

    for _ in range(5):

        cube = Cube()

        cube.execute_sequence(
            scramble
        )

        solver = IDAStarSolver(
            max_depth=5
        )

        result = solver.solve(
            cube
        )

        assert result.solved

        assert verify_solution(
            cube,
            result.moves
        )

    passed(
        "Test 12 - Repeated solver runs"
    )


# ============================================================
# TEST 13
# SOLVER RESET BEHAVIOR
# ============================================================

def test_solver_reset():

    solver = IDAStarSolver(
        max_depth=5
    )

    cube = Cube()

    cube.move("R")

    result1 = solver.solve(
        cube
    )

    assert result1.solved

    cube.reset()

    result2 = solver.solve(
        cube
    )

    assert result2.solved

    assert result2.moves == []

    assert result2.nodes_expanded == 0

    passed(
        "Test 13 - Solver reset behavior"
    )


# ============================================================
# TEST 14
# MAX DEPTH VALIDATION
# ============================================================

def test_max_depth_validation():

    try:

        IDAStarSolver(
            max_depth=-1
        )

        assert False

    except ValueError:

        pass

    try:

        IDAStarSolver(
            max_depth="5"
        )

        assert False

    except TypeError:

        pass

    passed(
        "Test 14 - max_depth validation"
    )


# ============================================================
# TEST 15
# ZERO DEPTH
# ============================================================

def test_zero_depth():

    cube = Cube()

    cube.move("R")

    solver = IDAStarSolver(
        max_depth=0
    )

    result = solver.solve(
        cube
    )

    assert not result.solved

    assert result.moves == []

    passed(
        "Test 15 - Zero-depth handling"
    )


# ============================================================
# TEST 16
# SOLUTION STRING
# ============================================================

def test_solution_string():

    cube = Cube()

    cube.move("R")

    solver = IDAStarSolver(
        max_depth=5
    )

    result = solver.solve(
        cube
    )

    assert result.solved

    parsed = parse_sequence(
        result.solution
    )

    assert parsed == result.moves

    passed(
        "Test 16 - Solution string consistency"
    )


# ============================================================
# TEST 17
# VERIFICATION REJECTION
# ============================================================

def test_wrong_solution_rejected():

    cube = Cube()

    cube.move("R")

    assert not verify_solution(
        cube,
        ["U"]
    )

    passed(
        "Test 17 - Wrong solution rejected"
    )


# ============================================================
# TEST 18
# MULTIPLE SCRAMBLE PATTERNS
# ============================================================

def test_multiple_patterns():

    scrambles = [
        "R U",
        "U R",
        "F R",
        "L D",
        "B U",
        "R F",
        "D L",
        "U2 R",
        "F2 U",
        "R' F"
    ]

    for scramble in scrambles:

        cube = Cube()

        cube.execute_sequence(
            scramble
        )

        solver = IDAStarSolver(
            max_depth=6
        )

        result = solver.solve(
            cube
        )

        assert result.solved

        assert verify_solution(
            cube,
            result.moves
        )

    passed(
        "Test 18 - Multiple scramble patterns"
    )


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    print("=" * 60)
    print("CUBEMIND AI - STAGE 06.12")
    print("SOLVER ROBUSTNESS TESTS")
    print("=" * 60)

    print()

    test_solved_cube()

    test_one_move()

    test_two_moves()

    test_three_moves()

    test_prime_move()

    test_double_move()

    test_different_faces()

    test_prime_moves_all_faces()

    test_double_moves_all_faces()

    test_valid_solution_moves()

    test_input_protection()

    test_repeated_runs()

    test_solver_reset()

    test_max_depth_validation()

    test_zero_depth()

    test_solution_string()

    test_wrong_solution_rejected()

    test_multiple_patterns()

    print()

    print("=" * 60)
    print(
        f"✓ ALL {TESTS_PASSED} STAGE 06.12 TESTS PASSED"
    )
    print("STAGE 06.12: VALID")
    print("=" * 60)