# ============================================================
# CubeMind AI
# Stage 06.8 - Solution Verification Tests
# ============================================================

from simulator.cube import Cube

from solver.solver import IDAStarSolver

from solver.verifier import (
    validate_solution,
    apply_solution,
    verify_solution,
    verification_report,
    verify_solver_result,
    assert_solution
)


# ============================================================
# TEST 1
# SOLVED CUBE + EMPTY SOLUTION
# ============================================================

def test_solved_cube():

    cube = Cube()

    assert cube.is_solved()

    assert verify_solution(
        cube,
        ""
    )

    print(
        "✓ Test 1 - Solved cube verified"
    )


# ============================================================
# TEST 2
# ONE MOVE
# ============================================================

def test_one_move():

    cube = Cube()

    cube.move("R")

    assert not cube.is_solved()

    solution = "R'"

    assert verify_solution(
        cube,
        solution
    )

    print(
        "✓ Test 2 - One-move solution verified"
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

    assert verify_solution(
        cube,
        "U' R'"
    )

    print(
        "✓ Test 3 - Two-move solution verified"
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

    assert verify_solution(
        cube,
        "F' U' R'"
    )

    print(
        "✓ Test 4 - Three-move solution verified"
    )


# ============================================================
# TEST 5
# WRONG SOLUTION
# ============================================================

def test_wrong_solution():

    cube = Cube()

    cube.move("R")

    assert not verify_solution(
        cube,
        "U"
    )

    print(
        "✓ Test 5 - Wrong solution rejected"
    )


# ============================================================
# TEST 6
# EMPTY SOLUTION ON UNSOLVED CUBE
# ============================================================

def test_empty_solution_unsolved():

    cube = Cube()

    cube.move("R")

    assert not verify_solution(
        cube,
        ""
    )

    print(
        "✓ Test 6 - Empty solution rejected"
    )


# ============================================================
# TEST 7
# INVALID MOVE
# ============================================================

def test_invalid_move():

    cube = Cube()

    try:

        verify_solution(
            cube,
            "X"
        )

        assert False

    except ValueError:

        pass

    print(
        "✓ Test 7 - Invalid move rejected"
    )


# ============================================================
# TEST 8
# APPLY SOLUTION DOES NOT MODIFY ORIGINAL
# ============================================================

def test_apply_solution_protection():

    cube = Cube()

    cube.execute_sequence(
        "R U F"
    )

    original_state = (
        cube.get_state()
    )

    solved_cube = apply_solution(
        cube,
        "F' U' R'"
    )

    assert solved_cube.is_solved()

    assert (
        cube.get_state()
        == original_state
    )

    print(
        "✓ Test 8 - Original cube protected"
    )


# ============================================================
# TEST 9
# SOLUTION LIST FORMAT
# ============================================================

def test_list_solution():

    cube = Cube()

    cube.execute_sequence(
        "R U F"
    )

    solution = [
        "F'",
        "U'",
        "R'"
    ]

    assert verify_solution(
        cube,
        solution
    )

    print(
        "✓ Test 9 - List solution format verified"
    )


# ============================================================
# TEST 10
# VERIFICATION REPORT
# ============================================================

def test_verification_report():

    cube = Cube()

    cube.execute_sequence(
        "R U F"
    )

    report = verification_report(
        cube,
        "F' U' R'"
    )

    assert report["valid"]

    assert not report["solved_before"]

    assert report["solved_after"]

    assert report["move_count"] == 3

    assert report["original_unchanged"]

    print(
        "✓ Test 10 - Verification report valid"
    )


# ============================================================
# TEST 11
# SOLVED CUBE REPORT
# ============================================================

def test_solved_cube_report():

    cube = Cube()

    report = verification_report(
        cube,
        ""
    )

    assert report["valid"]

    assert report["solved_before"]

    assert report["solved_after"]

    assert report["move_count"] == 0

    assert report["original_unchanged"]

    print(
        "✓ Test 11 - Solved-cube report valid"
    )


# ============================================================
# TEST 12
# IDA* RESULT VERIFICATION
# ============================================================

def test_solver_result():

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

    assert verify_solver_result(
        cube,
        result
    )

    print(
        "✓ Test 12 - IDA* result verified"
    )


# ============================================================
# TEST 13
# INVALID SOLVER RESULT
# ============================================================

def test_invalid_solver_result():

    cube = Cube()

    cube.move("R")

    class FakeResult:

        solved = True

        moves = [
            "U"
        ]

    result = FakeResult()

    assert not verify_solver_result(
        cube,
        result
    )

    print(
        "✓ Test 13 - Invalid solver result rejected"
    )


# ============================================================
# TEST 14
# ASSERT SOLUTION
# ============================================================

def test_assert_solution():

    cube = Cube()

    cube.execute_sequence(
        "R U F"
    )

    assert assert_solution(
        cube,
        "F' U' R'"
    )

    print(
        "✓ Test 14 - assert_solution passed"
    )


# ============================================================
# TEST 15
# MULTIPLE SCRAMBLES
# ============================================================

def test_multiple_scrambles():

    test_cases = [

        (
            "R",
            "R'"
        ),

        (
            "U",
            "U'"
        ),

        (
            "F",
            "F'"
        ),

        (
            "R U",
            "U' R'"
        ),

        (
            "F D",
            "D' F'"
        ),

        (
            "L B",
            "B' L'"
        ),

        (
            "R U F",
            "F' U' R'"
        ),

        (
            "R F L",
            "L' F' R'"
        )
    ]

    for scramble, solution in test_cases:

        cube = Cube()

        cube.execute_sequence(
            scramble
        )

        assert verify_solution(
            cube,
            solution
        )

    print(
        "✓ Test 15 - Multiple solutions verified"
    )


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    print("=" * 60)

    print(
        "CUBEMIND AI - STAGE 06.8"
    )

    print(
        "SOLUTION VERIFICATION TEST"
    )

    print("=" * 60)

    test_solved_cube()

    test_one_move()

    test_two_moves()

    test_three_moves()

    test_wrong_solution()

    test_empty_solution_unsolved()

    test_invalid_move()

    test_apply_solution_protection()

    test_list_solution()

    test_verification_report()

    test_solved_cube_report()

    test_solver_result()

    test_invalid_solver_result()

    test_assert_solution()

    test_multiple_scrambles()

    print()

    print("=" * 60)

    print(
        "✓ ALL SOLUTION VERIFICATION TESTS PASSED"
    )

    print(
        "STAGE 06.8: VALID"
    )

    print("=" * 60)