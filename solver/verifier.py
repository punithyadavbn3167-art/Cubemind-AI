# ============================================================
# CubeMind AI
# Stage 06.8 - Solution Verification
# ============================================================

from simulator.cube import Cube

from solver.moves import parse_sequence


# ============================================================
# BASIC VALIDATION
# ============================================================

def validate_cube(cube):
    """
    Verify that the input is a Cube object.
    """

    if not isinstance(cube, Cube):
        raise TypeError(
            "Expected Cube object."
        )


def validate_solution(solution):
    """
    Validate a solution move sequence.

    Accepts:
        "R U F"
        []
        ["R", "U", "F"]

    Returns:
        list of valid moves
    """

    if isinstance(solution, str):

        return parse_sequence(
            solution
        )

    if isinstance(solution, list):

        normalized = " ".join(
            solution
        )

        return parse_sequence(
            normalized
        )

    raise TypeError(
        "Solution must be a string or list."
    )


# ============================================================
# APPLY SOLUTION
# ============================================================

def apply_solution(
    cube,
    solution
):
    """
    Create a copy of the cube and apply
    the solution to the copy.

    The original cube is NOT modified.

    Returns:
        solved/test cube
    """

    validate_cube(
        cube
    )

    moves = validate_solution(
        solution
    )

    test_cube = Cube()

    test_cube.set_state(
        cube.get_state()
    )

    for move in moves:

        test_cube.move(
            move
        )

    return test_cube


# ============================================================
# VERIFY SOLUTION
# ============================================================

def verify_solution(
    cube,
    solution
):
    """
    Verify whether a solution actually solves
    the supplied cube.

    Returns:
        True  -> solution is correct
        False -> solution is incorrect
    """

    validate_cube(
        cube
    )

    moves = validate_solution(
        solution
    )

    # Already solved cube
    if cube.is_solved():

        return len(moves) == 0

    # Unsolved cube cannot be solved with
    # an empty solution.
    if len(moves) == 0:

        return False

    test_cube = apply_solution(
        cube,
        moves
    )

    return test_cube.is_solved()


# ============================================================
# DETAILED VERIFICATION
# ============================================================

def verification_report(
    cube,
    solution
):
    """
    Return detailed information about
    solution verification.
    """

    validate_cube(
        cube
    )

    moves = validate_solution(
        solution
    )

    original_state = (
        cube.get_state()
    )

    solved_before = (
        cube.is_solved()
    )

    test_cube = Cube()

    test_cube.set_state(
        original_state
    )

    for move in moves:

        test_cube.move(
            move
        )

    solved_after = (
        test_cube.is_solved()
    )

    original_unchanged = (
        cube.get_state()
        == original_state
    )

    valid = (
        solved_after
        if not solved_before
        else len(moves) == 0
    )

    return {
        "valid": valid,
        "solved_before": solved_before,
        "solved_after": solved_after,
        "move_count": len(moves),
        "moves": moves,
        "original_unchanged": original_unchanged
    }


# ============================================================
# VERIFY SOLVER RESULT
# ============================================================

def verify_solver_result(
    cube,
    result
):
    """
    Verify a SolverResult object.

    The result must claim to be solved and its
    moves must actually solve the cube.
    """

    validate_cube(
        cube
    )

    if not hasattr(
        result,
        "solved"
    ):
        raise TypeError(
            "Expected SolverResult object."
        )

    if not hasattr(
        result,
        "moves"
    ):
        raise TypeError(
            "Solver result must contain moves."
        )

    # If solver says it is not solved,
    # verification fails.
    if not result.solved:

        return False

    return verify_solution(
        cube,
        result.moves
    )


# ============================================================
# ASSERT VERIFICATION
# ============================================================

def assert_solution(
    cube,
    solution
):
    """
    Raise AssertionError if the solution
    does not solve the cube.
    """

    if not verify_solution(
        cube,
        solution
    ):

        raise AssertionError(
            "Solution does not solve the cube."
        )

    return True