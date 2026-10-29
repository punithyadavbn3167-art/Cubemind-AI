# ============================================================
# CubeMind AI
# Stage 06.7 - Scramble -> Solution Testing
# ============================================================

from simulator.cube import Cube

from solver.solver import IDAStarSolver

from solver.moves import (
    parse_sequence,
    inverse_sequence
)


# ============================================================
# HELPER
# ============================================================

def solve_and_verify(
    scramble,
    max_depth=10
):
    """
    Apply a scramble, solve the cube, apply the returned
    solution, and verify that the cube is solved.
    """

    # --------------------------------------------------------
    # Create cube
    # --------------------------------------------------------

    cube = Cube()

    # --------------------------------------------------------
    # Validate scramble
    # --------------------------------------------------------

    moves = parse_sequence(
        scramble
    )

    assert len(moves) > 0

    # --------------------------------------------------------
    # Apply scramble
    # --------------------------------------------------------

    cube.execute_sequence(
        scramble
    )

    # Cube should no longer be solved.
    assert not cube.is_solved()

    # --------------------------------------------------------
    # Save scrambled state
    # --------------------------------------------------------

    scrambled_state = (
        cube.get_state()
    )

    # --------------------------------------------------------
    # Solve
    # --------------------------------------------------------

    solver = IDAStarSolver(
        max_depth=max_depth
    )

    result = solver.solve(
        cube
    )

    # --------------------------------------------------------
    # Solver must report success
    # --------------------------------------------------------

    assert result.solved

    assert result.algorithm == "IDA*"

    # --------------------------------------------------------
    # Solver must return at least one move
    # --------------------------------------------------------

    assert len(
        result.moves
    ) > 0

    # --------------------------------------------------------
    # Input cube must remain unchanged
    # --------------------------------------------------------

    assert (
        cube.get_state()
        == scrambled_state
    )

    # --------------------------------------------------------
    # Validate returned solution moves
    # --------------------------------------------------------

    solution = " ".join(
        result.moves
    )

    parse_sequence(
        solution
    )

    # --------------------------------------------------------
    # Apply solution
    # --------------------------------------------------------

    cube.execute_sequence(
        solution
    )

    # --------------------------------------------------------
    # Final verification
    # --------------------------------------------------------

    assert cube.is_solved()

    return result


# ============================================================
# TEST 1
# ONE MOVE
# ============================================================

def test_one_move():

    result = solve_and_verify(
        "R",
        max_depth=5
    )

    assert result.move_count == 1

    print(
        "✓ Test 1 - R scramble solved"
    )


# ============================================================
# TEST 2
# TWO MOVES
# ============================================================

def test_two_moves():

    result = solve_and_verify(
        "R U",
        max_depth=6
    )

    assert result.move_count <= 2

    print(
        "✓ Test 2 - R U scramble solved"
    )


# ============================================================
# TEST 3
# THREE MOVES
# ============================================================

def test_three_moves():

    result = solve_and_verify(
        "R U F",
        max_depth=7
    )

    assert result.move_count <= 3

    print(
        "✓ Test 3 - R U F scramble solved"
    )


# ============================================================
# TEST 4
# FOUR MOVES
# ============================================================

def test_four_moves():

    result = solve_and_verify(
        "R U F L",
        max_depth=8
    )

    assert result.solved

    print(
        "✓ Test 4 - Four-move scramble solved"
    )


# ============================================================
# TEST 5
# DIFFERENT FACES
# ============================================================

def test_different_faces():

    scrambles = [
        "R U",
        "F D",
        "L B",
        "U R",
        "D F",
        "B L"
    ]

    for scramble in scrambles:

        result = solve_and_verify(
            scramble,
            max_depth=7
        )

        assert result.solved

    print(
        "✓ Test 5 - Different-face scrambles solved"
    )


# ============================================================
# TEST 6
# DOUBLE MOVES
# ============================================================

def test_double_moves():

    scrambles = [
        "R2",
        "U2",
        "F2",
        "L2",
        "D2",
        "B2"
    ]

    for scramble in scrambles:

        result = solve_and_verify(
            scramble,
            max_depth=6
        )

        assert result.solved

    print(
        "✓ Test 6 - Double-move scrambles solved"
    )


# ============================================================
# TEST 7
# PRIME MOVES
# ============================================================

def test_prime_moves():

    scrambles = [
        "R'",
        "U'",
        "F'",
        "L'",
        "D'",
        "B'"
    ]

    for scramble in scrambles:

        result = solve_and_verify(
            scramble,
            max_depth=5
        )

        assert result.solved

    print(
        "✓ Test 7 - Prime-move scrambles solved"
    )


# ============================================================
# TEST 8
# THREE-MOVE VARIATIONS
# ============================================================

def test_three_move_variations():

    scrambles = [
        "R U R'",
        "U R U'",
        "F R U",
        "L D F",
        "B U L",
        "R F D"
    ]

    for scramble in scrambles:

        result = solve_and_verify(
            scramble,
            max_depth=8
        )

        assert result.solved

    print(
        "✓ Test 8 - Three-move variations solved"
    )


# ============================================================
# TEST 9
# SOLUTION IS VALID MOVE SEQUENCE
# ============================================================

def test_solution_format():

    result = solve_and_verify(
        "R U F",
        max_depth=7
    )

    for move in result.moves:

        assert move in [
            "U", "U'", "U2",
            "D", "D'", "D2",
            "R", "R'", "R2",
            "L", "L'", "L2",
            "F", "F'", "F2",
            "B", "B'", "B2"
        ]

    print(
        "✓ Test 9 - Solution contains valid moves"
    )


# ============================================================
# TEST 10
# SOLUTION LENGTH
# ============================================================

def test_solution_length():

    result = solve_and_verify(
        "R U F",
        max_depth=7
    )

    assert (
        result.move_count
        <= 7
    )

    assert (
        result.move_count
        == len(result.moves)
    )

    print(
        "✓ Test 10 - Solution length valid"
    )


# ============================================================
# TEST 11
# SOLUTION STRING
# ============================================================

def test_solution_string():

    result = solve_and_verify(
        "R U F",
        max_depth=7
    )

    expected = " ".join(
        result.moves
    )

    assert result.solution == expected

    print(
        "✓ Test 11 - Solution string valid"
    )


# ============================================================
# TEST 12
# SCRAMBLE + INVERSE REFERENCE
# ============================================================

def test_inverse_reference():

    scramble = "R U F"

    inverse = inverse_sequence(
        scramble
    )

    cube = Cube()

    cube.execute_sequence(
        scramble
    )

    cube.execute_sequence(
        " ".join(inverse)
    )

    assert cube.is_solved()

    print(
        "✓ Test 12 - Scramble inverse reference verified"
    )


# ============================================================
# TEST 13
# INPUT STATE PROTECTION
# ============================================================

def test_input_state_protection():

    cube = Cube()

    cube.execute_sequence(
        "R U F"
    )

    original_state = (
        cube.get_state()
    )

    solver = IDAStarSolver(
        max_depth=7
    )

    result = solver.solve(
        cube
    )

    assert result.solved

    assert (
        cube.get_state()
        == original_state
    )

    print(
        "✓ Test 13 - Solver preserves input state"
    )


# ============================================================
# TEST 14
# SOLUTION REALLY SOLVES
# ============================================================

def test_final_solution():

    scrambles = [
        "R",
        "U",
        "F",
        "R U",
        "R F",
        "U L",
        "F D",
        "R U F",
        "R F L",
        "U R B"
    ]

    for scramble in scrambles:

        cube = Cube()

        cube.execute_sequence(
            scramble
        )

        solver = IDAStarSolver(
            max_depth=8
        )

        result = solver.solve(
            cube
        )

        assert result.solved

        solution = " ".join(
            result.moves
        )

        cube.execute_sequence(
            solution
        )

        assert cube.is_solved()

    print(
        "✓ Test 14 - Final solution verification passed"
    )


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    print("=" * 60)

    print(
        "CUBEMIND AI - STAGE 06.7"
    )

    print(
        "SCRAMBLE -> SOLUTION TEST"
    )

    print("=" * 60)

    test_one_move()

    test_two_moves()

    test_three_moves()

    test_four_moves()

    test_different_faces()

    test_double_moves()

    test_prime_moves()

    test_three_move_variations()

    test_solution_format()

    test_solution_length()

    test_solution_string()

    test_inverse_reference()

    test_input_state_protection()

    test_final_solution()

    print()

    print("=" * 60)

    print(
        "✓ ALL SCRAMBLE -> SOLUTION TESTS PASSED"
    )

    print(
        "STAGE 06.7: VALID"
    )

    print("=" * 60)