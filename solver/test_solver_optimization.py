# ============================================================
# CubeMind AI
# Stage 06.13 - Solver Search Optimization Tests
# ============================================================

from simulator.cube import Cube

from solver.solver import IDAStarSolver

from solver.heuristic import (
    simple_heuristic,
    optimized_heuristic,
    misplaced_stickers
)

from solver.verifier import (
    verify_solution
)


# ============================================================
# TEST 1
# SOLVED CUBE HEURISTIC
# ============================================================

def test_solved_heuristic():

    cube = Cube()

    assert simple_heuristic(
        cube
    ) == 0

    assert optimized_heuristic(
        cube
    ) == 0

    assert misplaced_stickers(
        cube
    ) == 0

    print(
        "✓ Test 1 - Solved heuristic"
    )


# ============================================================
# TEST 2
# ONE MOVE HEURISTIC
# ============================================================

def test_one_move_heuristic():

    cube = Cube()

    cube.move("R")

    assert not cube.is_solved()

    h = optimized_heuristic(
        cube
    )

    assert h >= 1

    print(
        "✓ Test 2 - One-move heuristic"
    )


# ============================================================
# TEST 3
# TWO MOVE SCRAMBLE
# ============================================================

def test_two_move_scramble():

    cube = Cube()

    cube.execute_sequence(
        "R U"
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

    print(
        "✓ Test 3 - Two-move optimized solve"
    )


# ============================================================
# TEST 4
# THREE MOVE SCRAMBLE
# ============================================================

def test_three_move_scramble():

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

    assert verify_solution(
        cube,
        result.moves
    )

    print(
        "✓ Test 4 - Three-move optimized solve"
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

    print(
        "✓ Test 5 - Prime move optimized solve"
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

    print(
        "✓ Test 6 - Double move optimized solve"
    )


# ============================================================
# TEST 7
# ALL SIX FACES
# ============================================================

def test_all_faces():

    faces = [
        "U",
        "D",
        "R",
        "L",
        "F",
        "B"
    ]

    for move in faces:

        cube = Cube()

        cube.move(
            move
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

    print(
        "✓ Test 7 - All faces optimized"
    )


# ============================================================
# TEST 8
# NO CONSECUTIVE SAME FACE
# ============================================================

def test_no_same_face_consecutive():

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

    moves = result.moves

    for i in range(
        1,
        len(moves)
    ):

        assert (
            moves[i][0]
            != moves[i - 1][0]
        )

    print(
        "✓ Test 8 - Same-face pruning verified"
    )


# ============================================================
# TEST 9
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

    assert (
        cube.get_state()
        == original
    )

    print(
        "✓ Test 9 - Input protection"
    )


# ============================================================
# TEST 10
# REPEATED SOLVES
# ============================================================

def test_repeated_solves():

    scrambles = [
        "R",
        "U",
        "F",
        "R U",
        "U F",
        "R U F"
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

    print(
        "✓ Test 10 - Repeated optimized solves"
    )


# ============================================================
# TEST 11
# INVALID MAX DEPTH
# ============================================================

def test_invalid_depth():

    try:

        IDAStarSolver(
            max_depth=-1
        )

        assert False

    except ValueError:

        pass

    try:

        IDAStarSolver(
            max_depth="10"
        )

        assert False

    except TypeError:

        pass

    print(
        "✓ Test 11 - Invalid max_depth handling"
    )


# ============================================================
# TEST 12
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

    print(
        "✓ Test 12 - Zero-depth handling"
    )


# ============================================================
# TEST 13
# NODE COUNT
# ============================================================

def test_node_count():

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

    assert (
        result.nodes_expanded > 0
    )

    assert isinstance(
        result.nodes_expanded,
        int
    )

    print(
        "✓ Test 13 - Node expansion tracking"
    )


# ============================================================
# TEST 14
# SOLUTION VALIDATION
# ============================================================

def test_solution_validation():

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

    assert verify_solution(
        cube,
        result.moves
    )

    print(
        "✓ Test 14 - Independent verification"
    )


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    print("=" * 60)

    print(
        "CUBEMIND AI - STAGE 06.13"
    )

    print(
        "SOLVER SEARCH OPTIMIZATION"
    )

    print("=" * 60)

    print()

    test_solved_heuristic()

    test_one_move_heuristic()

    test_two_move_scramble()

    test_three_move_scramble()

    test_prime_move()

    test_double_move()

    test_all_faces()

    test_no_same_face_consecutive()

    test_input_protection()

    test_repeated_solves()

    test_invalid_depth()

    test_zero_depth()

    test_node_count()

    test_solution_validation()

    print()

    print("=" * 60)

    print(
        "✓ ALL 14 STAGE 06.13 TESTS PASSED"
    )

    print(
        "STAGE 06.13: VALID"
    )

    print("=" * 60)