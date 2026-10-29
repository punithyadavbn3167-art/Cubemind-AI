# ============================================================
# CubeMind AI
# Stage 06.15-B - Stronger Heuristic IDA* Integration
# ============================================================

from simulator.cube import Cube

from solver.solver import IDAStarSolver
from solver.heuristic import stronger_heuristic
from solver.verifier import verify_solution


TEST_CASES = [
    "R",
    "U",
    "F",
    "L",
    "D",
    "B",

    "R U",
    "F R",
    "U L",
    "D B",

    "R U F",
    "L D B",

    "R U R'",
    "F R U'",

    "R U F L",
    "D B R U",
]


MAX_DEPTH = 10


def test_stronger_heuristic_values():

    for scramble in TEST_CASES:

        cube = Cube()

        cube.execute_sequence(
            scramble
        )

        h = stronger_heuristic(
            cube
        )

        assert isinstance(
            h,
            int
        )

        assert h >= 0

        assert h <= MAX_DEPTH

    print(
        "✓ Test 1 - Stronger heuristic values"
    )


def test_idastar_integration():

    for scramble in TEST_CASES:

        cube = Cube()

        cube.execute_sequence(
            scramble
        )

        solver = IDAStarSolver(
            max_depth=MAX_DEPTH
        )

        result = solver.solve(
            cube
        )

        assert result.solved, (
            f"Failed: {scramble}"
        )

        assert verify_solution(
            cube,
            result.moves
        )

    print(
        "✓ Test 2 - IDA* stronger heuristic integration"
    )


def test_input_unchanged():

    cube = Cube()

    cube.execute_sequence(
        "R U F L"
    )

    before = cube.get_state()

    solver = IDAStarSolver(
        max_depth=MAX_DEPTH
    )

    result = solver.solve(
        cube
    )

    after = cube.get_state()

    assert result.solved

    assert before == after

    print(
        "✓ Test 3 - Input cube unchanged"
    )


def test_repeated_solves():

    for _ in range(3):

        cube = Cube()

        cube.execute_sequence(
            "R U F R'"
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
        "✓ Test 4 - Repeated stronger-heuristic solves"
    )


def test_node_tracking():

    cube = Cube()

    cube.execute_sequence(
        "R U F L"
    )

    solver = IDAStarSolver(
        max_depth=MAX_DEPTH
    )

    result = solver.solve(
        cube
    )

    assert result.solved

    assert isinstance(
        result.nodes_expanded,
        int
    )

    assert result.nodes_expanded >= 0

    print(
        "✓ Test 5 - Node expansion tracking"
    )


def test_solved_cube():

    cube = Cube()

    solver = IDAStarSolver(
        max_depth=MAX_DEPTH
    )

    result = solver.solve(
        cube
    )

    assert result.solved

    assert result.moves == []

    assert result.nodes_expanded == 0

    print(
        "✓ Test 6 - Solved cube"
    )


def main():

    print("=" * 60)

    print(
        "CUBEMIND AI - STAGE 06.15-B"
    )

    print(
        "STRONGER HEURISTIC IDA* INTEGRATION"
    )

    print("=" * 60)

    print()

    test_stronger_heuristic_values()

    test_idastar_integration()

    test_input_unchanged()

    test_repeated_solves()

    test_node_tracking()

    test_solved_cube()

    print()

    print("=" * 60)

    print(
        "✓ ALL 6 STAGE 06.15-B TESTS PASSED"
    )

    print(
        "STAGE 06.15-B: VALID"
    )

    print("=" * 60)


if __name__ == "__main__":
    main()