# ============================================================
# CubeMind AI
# Stage 06.6 - IDA* Solver Tests
# ============================================================

from simulator.cube import Cube

from solver.solver import (
    IDAStarSolver
)


# ============================================================
# TEST 1
# SOLVED CUBE
# ============================================================

def test_solved_cube():

    cube = Cube()

    solver = IDAStarSolver(
        max_depth=10
    )

    result = solver.solve(
        cube
    )

    assert result.solved

    assert result.moves == []

    assert result.move_count == 0

    assert result.algorithm == "IDA*"

    print(
        "✓ Test 1 - IDA* solves solved cube"
    )


# ============================================================
# TEST 2
# ONE MOVE
# ============================================================

def test_one_move():

    cube = Cube()

    cube.move(
        "R"
    )

    solver = IDAStarSolver(
        max_depth=5
    )

    result = solver.solve(
        cube
    )

    assert result.solved

    assert result.move_count == 1

    print(
        "✓ Test 2 - IDA* solves 1-move scramble"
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

    solver = IDAStarSolver(
        max_depth=6
    )

    result = solver.solve(
        cube
    )

    assert result.solved

    assert result.move_count <= 2

    print(
        "✓ Test 3 - IDA* solves 2-move scramble"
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

    solver = IDAStarSolver(
        max_depth=7
    )

    result = solver.solve(
        cube
    )

    assert result.solved

    assert result.move_count <= 3

    print(
        "✓ Test 4 - IDA* solves 3-move scramble"
    )


# ============================================================
# TEST 5
# SOLUTION VERIFICATION
# ============================================================

def test_solution_verification():

    cube = Cube()

    cube.execute_sequence(
        "R U F"
    )

    solver = IDAStarSolver(
        max_depth=7
    )

    result = solver.solve(
        cube
    )

    assert result.solved

    cube.execute_sequence(
        " ".join(
            result.moves
        )
    )

    assert cube.is_solved()

    print(
        "✓ Test 5 - Returned IDA* solution verified"
    )


# ============================================================
# TEST 6
# INPUT UNCHANGED
# ============================================================

def test_input_unchanged():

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

    solver.solve(
        cube
    )

    assert (
        cube.get_state()
        == original_state
    )

    print(
        "✓ Test 6 - Input cube unchanged"
    )


# ============================================================
# TEST 7
# DEPTH LIMIT
# ============================================================

def test_depth_limit():

    cube = Cube()

    cube.execute_sequence(
        "R U F"
    )

    solver = IDAStarSolver(
        max_depth=1
    )

    result = solver.solve(
        cube
    )

    assert not result.solved

    assert result.moves == []

    print(
        "✓ Test 7 - IDA* depth limit working"
    )


# ============================================================
# TEST 8
# NODE COUNT
# ============================================================

def test_node_count():

    cube = Cube()

    cube.move(
        "R"
    )

    solver = IDAStarSolver(
        max_depth=5
    )

    result = solver.solve(
        cube
    )

    assert result.solved

    assert (
        result.nodes_expanded > 0
    )

    print(
        "✓ Test 8 - IDA* node counting working"
    )


# ============================================================
# TEST 9
# MOVE INVERSES
# ============================================================

def test_move_inverses():

    scrambles = [
        "R",
        "U",
        "F",
        "L",
        "D",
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

        cube.execute_sequence(
            " ".join(
                result.moves
            )
        )

        assert cube.is_solved()

    print(
        "✓ Test 9 - IDA* solves all single-face scrambles"
    )


# ============================================================
# TEST 10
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

        cube = Cube()

        cube.move(
            scramble
        )

        solver = IDAStarSolver(
            max_depth=6
        )

        result = solver.solve(
            cube
        )

        assert result.solved

        cube.execute_sequence(
            " ".join(
                result.moves
            )
        )

        assert cube.is_solved()

    print(
        "✓ Test 10 - IDA* solves double moves"
    )


# ============================================================
# TEST 11
# MULTIPLE SHORT SCRAMBLES
# ============================================================

def test_multiple_scrambles():

    scrambles = [
        "R U",
        "R F",
        "U L",
        "F D",
        "R U F",
        "R F L",
        "U R B",
        "F L D"
    ]

    solver = IDAStarSolver(
        max_depth=8
    )

    for scramble in scrambles:

        cube = Cube()

        cube.execute_sequence(
            scramble
        )

        result = solver.solve(
            cube
        )

        assert result.solved

        cube.execute_sequence(
            " ".join(
                result.moves
            )
        )

        assert cube.is_solved()

    print(
        "✓ Test 11 - Multiple short scrambles solved"
    )


# ============================================================
# TEST 12
# INVALID TYPE
# ============================================================

def test_invalid_type():

    solver = IDAStarSolver()

    try:

        solver.solve(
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
        "✓ Test 13 - IDA* depth validation working"
    )


# ============================================================
# TEST 14
# ALGORITHM NAME
# ============================================================

def test_algorithm_name():

    solver = IDAStarSolver()

    assert (
        solver.name
        == "IDA*"
    )

    print(
        "✓ Test 14 - IDA* algorithm name correct"
    )


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    print("=" * 60)

    print(
        "CUBEMIND AI - STAGE 06.6"
    )

    print(
        "IDA* SOLVER TEST"
    )

    print("=" * 60)

    test_solved_cube()

    test_one_move()

    test_two_moves()

    test_three_moves()

    test_solution_verification()

    test_input_unchanged()

    test_depth_limit()

    test_node_count()

    test_move_inverses()

    test_double_moves()

    test_multiple_scrambles()

    test_invalid_type()

    test_invalid_depth()

    test_algorithm_name()

    print()

    print("=" * 60)

    print(
        "✓ ALL IDA* SOLVER TESTS PASSED"
    )

    print(
        "STAGE 06.6: VALID"
    )

    print("=" * 60)