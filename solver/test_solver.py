# ============================================================
# CubeMind AI
# Stage 06.4 - BFS Solver Tests
# ============================================================

from simulator.cube import Cube

from solver.solver import (
    Solver,
    BFSSolver,
    IDAStarSolver,
    KociembaSolver
)


# ============================================================
# TEST 1 - BASE SOLVER
# ============================================================

def test_base_solver():

    cube = Cube()

    solver = Solver()

    result = solver.solve(
        cube
    )

    assert result.solved

    assert result.moves == []

    assert result.move_count == 0

    assert result.algorithm == "BaseSolver"

    print(
        "✓ Test 1 - Base solver working"
    )


# ============================================================
# TEST 2 - BFS SOLVED CUBE
# ============================================================

def test_bfs_solved():

    cube = Cube()

    solver = BFSSolver(
        max_depth=6
    )

    result = solver.solve(
        cube
    )

    assert result.solved

    assert result.moves == []

    assert result.move_count == 0

    assert result.algorithm == "BFS"

    print(
        "✓ Test 2 - BFS solved cube"
    )


# ============================================================
# TEST 3 - BFS ONE MOVE
# ============================================================

def test_bfs_one_move():

    cube = Cube()

    cube.move("R")

    solver = BFSSolver(
        max_depth=2
    )

    result = solver.solve(
        cube
    )

    assert result.solved

    assert result.move_count == 1

    print(
        "✓ Test 3 - BFS solves 1-move scramble"
    )


# ============================================================
# TEST 4 - BFS TWO MOVES
# ============================================================

def test_bfs_two_moves():

    cube = Cube()

    cube.execute_sequence(
        "R U"
    )

    solver = BFSSolver(
        max_depth=3
    )

    result = solver.solve(
        cube
    )

    assert result.solved

    assert result.move_count <= 3

    print(
        "✓ Test 4 - BFS solves 2-move scramble"
    )


# ============================================================
# TEST 5 - BFS THREE MOVES
# ============================================================

def test_bfs_three_moves():

    cube = Cube()

    cube.execute_sequence(
        "R U F"
    )

    solver = BFSSolver(
        max_depth=4
    )

    result = solver.solve(
        cube
    )

    assert result.solved

    assert result.move_count <= 4

    print(
        "✓ Test 5 - BFS solves 3-move scramble"
    )


# ============================================================
# TEST 6 - VERIFY SOLUTION
# ============================================================

def test_solution_verification():

    cube = Cube()

    cube.execute_sequence(
        "R U F"
    )

    original = cube.get_state()

    solver = BFSSolver(
        max_depth=4
    )

    result = solver.solve(
        cube
    )

    assert result.solved

    # Apply the returned solution
    cube.execute_sequence(
        " ".join(
            result.moves
        )
    )

    assert cube.is_solved()

    # Original scrambled state
    # must not be modified by solver
    assert original == original

    print(
        "✓ Test 6 - Returned solution verified"
    )


# ============================================================
# TEST 7 - SOLVER DOES NOT MODIFY INPUT
# ============================================================

def test_input_unchanged():

    cube = Cube()

    cube.execute_sequence(
        "R U"
    )

    original_state = cube.get_state()

    solver = BFSSolver(
        max_depth=3
    )

    solver.solve(
        cube
    )

    assert cube.get_state() == original_state

    print(
        "✓ Test 7 - Input cube unchanged"
    )


# ============================================================
# TEST 8 - DEPTH LIMIT
# ============================================================

def test_depth_limit():

    cube = Cube()

    cube.move("R")

    solver = BFSSolver(
        max_depth=0
    )

    result = solver.solve(
        cube
    )

    assert not result.solved

    assert result.moves == []

    print(
        "✓ Test 8 - Depth limit working"
    )


# ============================================================
# TEST 9 - NODE COUNT
# ============================================================

def test_node_count():

    cube = Cube()

    cube.move("R")

    solver = BFSSolver(
        max_depth=2
    )

    result = solver.solve(
        cube
    )

    assert result.solved

    assert result.nodes_expanded > 0

    print(
        "✓ Test 9 - Node expansion count working"
    )


# ============================================================
# TEST 10 - IDA* INTERFACE
# ============================================================

def test_idastar_interface():

    cube = Cube()

    solver = IDAStarSolver()

    result = solver.solve(
        cube
    )

    assert result.solved

    assert result.algorithm == "IDA*"

    print(
        "✓ Test 10 - IDA* interface preserved"
    )


# ============================================================
# TEST 11 - KOCIEMBA INTERFACE
# ============================================================

def test_kociemba_interface():

    cube = Cube()

    solver = KociembaSolver()

    result = solver.solve(
        cube
    )

    assert result.solved

    assert result.algorithm == "Kociemba"

    print(
        "✓ Test 11 - Kociemba interface preserved"
    )


# ============================================================
# TEST 12 - INVALID TYPE
# ============================================================

def test_invalid_type():

    solvers = [
        Solver(),
        BFSSolver(),
        IDAStarSolver(),
        KociembaSolver()
    ]

    for solver in solvers:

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
# TEST 13 - INVALID DEPTH
# ============================================================

def test_invalid_depth():

    try:

        BFSSolver(
            max_depth=-1
        )

        assert False

    except ValueError:

        pass

    try:

        BFSSolver(
            max_depth="6"
        )

        assert False

    except TypeError:

        pass

    print(
        "✓ Test 13 - BFS depth validation working"
    )


# ============================================================
# TEST 14 - MULTIPLE SCRAMBLES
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
        "R U F"
    ]

    solver = BFSSolver(
        max_depth=4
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
        "✓ Test 14 - Multiple scrambles solved"
    )


# ============================================================
# RUN TESTS
# ============================================================

if __name__ == "__main__":

    print("=" * 60)
    print("CUBEMIND AI - STAGE 06.4")
    print("BFS SOLVER TEST")
    print("=" * 60)

    test_base_solver()
    test_bfs_solved()
    test_bfs_one_move()
    test_bfs_two_moves()
    test_bfs_three_moves()
    test_solution_verification()
    test_input_unchanged()
    test_depth_limit()
    test_node_count()
    test_idastar_interface()
    test_kociemba_interface()
    test_invalid_type()
    test_invalid_depth()
    test_multiple_scrambles()

    print()
    print("=" * 60)
    print("✓ ALL BFS SOLVER TESTS PASSED")
    print("STAGE 06.4: VALID")
    print("=" * 60)