# ============================================================
# CubeMind AI
# Stage 06.5 - Heuristic Search Foundation Tests
# ============================================================

from simulator.cube import Cube

from solver.heuristic import (
    misplaced_stickers,
    misplaced_stickers_heuristic,
    simple_heuristic,
    heuristic,
    heuristic_info,
    is_goal,
    compare_heuristics
)


# ============================================================
# TEST 1
# SOLVED CUBE HEURISTIC
# ============================================================

def test_solved_cube():

    cube = Cube()

    value = heuristic(
        cube
    )

    assert value == 0

    print(
        "✓ Test 1 - Solved cube heuristic = 0"
    )


# ============================================================
# TEST 2
# SOLVED CUBE MISPLACED STICKERS
# ============================================================

def test_solved_misplaced_stickers():

    cube = Cube()

    value = misplaced_stickers(
        cube
    )

    assert value == 0

    print(
        "✓ Test 2 - Solved cube has 0 misplaced stickers"
    )


# ============================================================
# TEST 3
# ONE MOVE SCRAMBLE
# ============================================================

def test_one_move():

    cube = Cube()

    cube.move("R")

    value = heuristic(
        cube
    )

    assert value > 0

    print(
        "✓ Test 3 - One-move scramble detected"
    )


# ============================================================
# TEST 4
# TWO MOVE SCRAMBLE
# ============================================================

def test_two_moves():

    cube = Cube()

    cube.execute_sequence(
        "R U"
    )

    value = heuristic(
        cube
    )

    assert value > 0

    print(
        "✓ Test 4 - Two-move scramble detected"
    )


# ============================================================
# TEST 5
# THREE MOVE SCRAMBLE
# ============================================================

def test_three_moves():

    cube = Cube()

    cube.execute_sequence(
        "R U F"
    )

    value = heuristic(
        cube
    )

    assert value > 0

    print(
        "✓ Test 5 - Three-move scramble detected"
    )


# ============================================================
# TEST 6
# HEURISTIC FUNCTION CONSISTENCY
# ============================================================

def test_heuristic_consistency():

    cube = Cube()

    cube.execute_sequence(
        "R U F"
    )

    value1 = heuristic(
        cube
    )

    value2 = misplaced_stickers_heuristic(
        cube
    )

    assert value1 == value2

    print(
        "✓ Test 6 - Heuristic functions consistent"
    )


# ============================================================
# TEST 7
# SIMPLE HEURISTIC
# ============================================================

def test_simple_heuristic():

    solved = Cube()

    assert simple_heuristic(
        solved
    ) == 0

    scrambled = Cube()

    scrambled.move(
        "R"
    )

    assert simple_heuristic(
        scrambled
    ) == 1

    print(
        "✓ Test 7 - Simple heuristic working"
    )


# ============================================================
# TEST 8
# GOAL TEST
# ============================================================

def test_goal():

    cube = Cube()

    assert is_goal(
        cube
    )

    cube.move(
        "R"
    )

    assert not is_goal(
        cube
    )

    print(
        "✓ Test 8 - Goal detection working"
    )


# ============================================================
# TEST 9
# HEURISTIC INFORMATION
# ============================================================

def test_heuristic_info():

    cube = Cube()

    info = heuristic_info(
        cube
    )

    assert isinstance(
        info,
        dict
    )

    assert (
        "misplaced_stickers"
        in info
    )

    assert (
        "heuristic"
        in info
    )

    assert info[
        "misplaced_stickers"
    ] == 0

    assert info[
        "heuristic"
    ] == 0

    print(
        "✓ Test 9 - Heuristic information working"
    )


# ============================================================
# TEST 10
# HEURISTIC COMPARISON
# ============================================================

def test_compare_heuristics():

    cube = Cube()

    cube.execute_sequence(
        "R U"
    )

    result = compare_heuristics(
        cube
    )

    assert isinstance(
        result,
        dict
    )

    assert (
        "misplaced_stickers"
        in result
    )

    assert (
        "simple"
        in result
    )

    assert (
        result["misplaced_stickers"]
        > 0
    )

    assert (
        result["simple"]
        == 1
    )

    print(
        "✓ Test 10 - Heuristic comparison working"
    )


# ============================================================
# TEST 11
# INPUT CUBE UNCHANGED
# ============================================================

def test_input_unchanged():

    cube = Cube()

    cube.execute_sequence(
        "R U F"
    )

    original_state = (
        cube.get_state()
    )

    heuristic(
        cube
    )

    assert (
        cube.get_state()
        == original_state
    )

    print(
        "✓ Test 11 - Heuristic does not modify cube"
    )


# ============================================================
# TEST 12
# TYPE VALIDATION
# ============================================================

def test_invalid_type():

    functions = [
        misplaced_stickers,
        misplaced_stickers_heuristic,
        simple_heuristic,
        heuristic,
        heuristic_info,
        is_goal,
        compare_heuristics
    ]

    for function in functions:

        try:

            function(
                "not a cube"
            )

            assert False

        except TypeError:

            pass

    print(
        "✓ Test 12 - Type validation working"
    )


# ============================================================
# TEST 13
# MOVE + INVERSE
# ============================================================

def test_move_inverse():

    moves = [
        ("R", "R'"),
        ("U", "U'"),
        ("F", "F'"),
        ("L", "L'"),
        ("D", "D'"),
        ("B", "B'")
    ]

    for move, inverse in moves:

        cube = Cube()

        cube.move(
            move
        )

        assert (
            heuristic(cube)
            > 0
        )

        cube.move(
            inverse
        )

        assert (
            heuristic(cube)
            == 0
        )

    print(
        "✓ Test 13 - Move/inverse heuristic recovery working"
    )


# ============================================================
# TEST 14
# DOUBLE MOVES
# ============================================================

def test_double_moves():

    moves = [
        "R2",
        "U2",
        "F2",
        "L2",
        "D2",
        "B2"
    ]

    for move in moves:

        cube = Cube()

        cube.move(
            move
        )

        assert (
            heuristic(cube)
            > 0
        )

    print(
        "✓ Test 14 - Double moves detected"
    )


# ============================================================
# TEST 15
# MULTIPLE SCRAMBLES
# ============================================================

def test_multiple_scrambles():

    scrambles = [
        "R",
        "U",
        "F",
        "R U",
        "R F",
        "U L",
        "F D",
        "R U F",
        "R U F L",
        "R U F L D",
        "R U F L D B"
    ]

    for scramble in scrambles:

        cube = Cube()

        cube.execute_sequence(
            scramble
        )

        value = heuristic(
            cube
        )

        assert value > 0

    print(
        "✓ Test 15 - Multiple scrambles evaluated"
    )


# ============================================================
# MAIN TEST RUNNER
# ============================================================

if __name__ == "__main__":

    print("=" * 60)

    print(
        "CUBEMIND AI - STAGE 06.5"
    )

    print(
        "HEURISTIC SEARCH FOUNDATION TEST"
    )

    print("=" * 60)

    test_solved_cube()

    test_solved_misplaced_stickers()

    test_one_move()

    test_two_moves()

    test_three_moves()

    test_heuristic_consistency()

    test_simple_heuristic()

    test_goal()

    test_heuristic_info()

    test_compare_heuristics()

    test_input_unchanged()

    test_invalid_type()

    test_move_inverse()

    test_double_moves()

    test_multiple_scrambles()

    print()

    print("=" * 60)

    print(
        "✓ ALL HEURISTIC TESTS PASSED"
    )

    print(
        "STAGE 06.5: VALID"
    )

    print("=" * 60)