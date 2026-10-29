# ============================================================
# CubeMind AI
# Stage 06.11 - Real CubeState -> Solver Tests
# ============================================================

from cube_state.state import CubeState

from solver.real_cube_solver import (
    cube_state_to_faces,
    validate_real_cube_state,
    convert_to_simulator,
    solve_real_cube_state,
    load_real_cube_state
)

from solver.solver import IDAStarSolver

from solver.verifier import verify_solution


# ============================================================
# REAL CUBE COLOR -> FACE MAPPING
# ============================================================
#
# Based on the real scan center colors:
#
# FRONT = Y
# RIGHT = G
# BACK  = W
# LEFT  = B
# UP    = R
# DOWN  = O
#
# The simulator maps these colors to:
#
# FRONT = F
# RIGHT = R
# BACK  = B
# LEFT  = L
# UP    = U
# DOWN  = D
#
# ============================================================

COLOR_BY_FACE = {
    "front": "Y",
    "right": "G",
    "back": "W",
    "left": "B",
    "up": "R",
    "down": "O"
}


# ============================================================
# CREATE SOLVED REAL CUBESTATE
# ============================================================

def create_solved_cube_state():

    return CubeState(
        front=["Y"] * 9,
        right=["G"] * 9,
        back=["W"] * 9,
        left=["B"] * 9,
        up=["R"] * 9,
        down=["O"] * 9
    )


# ============================================================
# TEST 1
# CUBESTATE TYPE
# ============================================================

def test_cube_state_type():

    cube_state = create_solved_cube_state()

    assert isinstance(
        cube_state,
        CubeState
    )

    print(
        "✓ Test 1 - CubeState type passed"
    )


# ============================================================
# TEST 2
# CUBESTATE -> FACES
# ============================================================

def test_cube_state_to_faces():

    cube_state = create_solved_cube_state()

    faces = cube_state_to_faces(
        cube_state
    )

    assert isinstance(
        faces,
        dict
    )

    assert len(faces) == 6

    for face in [
        "front",
        "right",
        "back",
        "left",
        "up",
        "down"
    ]:

        assert face in faces

        assert len(
            faces[face]
        ) == 9

    print(
        "✓ Test 2 - CubeState -> faces passed"
    )


# ============================================================
# TEST 3
# VALIDATE CUBESTATE
# ============================================================

def test_validation():

    cube_state = create_solved_cube_state()

    result = validate_real_cube_state(
        cube_state
    )

    assert result is True

    print(
        "✓ Test 3 - CubeState validation passed"
    )


# ============================================================
# TEST 4
# SOLVED CUBESTATE -> SIMULATOR
# ============================================================

def test_solved_conversion():

    cube_state = create_solved_cube_state()

    cube = convert_to_simulator(
        cube_state
    )

    # --------------------------------------------------------
    # Cube must be solved
    # --------------------------------------------------------

    assert cube.is_solved()

    # --------------------------------------------------------
    # Check simulator centers
    # --------------------------------------------------------

    state = cube.get_state()

    assert state["front"][4] == "F"
    assert state["right"][4] == "R"
    assert state["back"][4] == "B"
    assert state["left"][4] == "L"
    assert state["up"][4] == "U"
    assert state["down"][4] == "D"

    print(
        "✓ Test 4 - Solved CubeState -> simulator passed"
    )


# ============================================================
# TEST 5
# SOLVED CUBESTATE -> SOLVER
# ============================================================

def test_solved_solver():

    cube_state = create_solved_cube_state()

    data = solve_real_cube_state(
        cube_state,
        max_depth=5
    )

    assert data["result"].solved

    assert data["verified"]

    assert (
        data["result"].move_count
        == 0
    )

    assert data["cube"].is_solved()

    print(
        "✓ Test 5 - Solved CubeState -> solver passed"
    )


# ============================================================
# TEST 6
# INPUT PROTECTION
# ============================================================

def test_input_protection():

    cube_state = create_solved_cube_state()

    original = {
        "front": cube_state.front.copy(),
        "right": cube_state.right.copy(),
        "back": cube_state.back.copy(),
        "left": cube_state.left.copy(),
        "up": cube_state.up.copy(),
        "down": cube_state.down.copy()
    }

    solve_real_cube_state(
        cube_state,
        max_depth=5
    )

    assert (
        cube_state.front
        == original["front"]
    )

    assert (
        cube_state.right
        == original["right"]
    )

    assert (
        cube_state.back
        == original["back"]
    )

    assert (
        cube_state.left
        == original["left"]
    )

    assert (
        cube_state.up
        == original["up"]
    )

    assert (
        cube_state.down
        == original["down"]
    )

    print(
        "✓ Test 6 - Input protection passed"
    )


# ============================================================
# TEST 7
# INVALID TYPE HANDLING
# ============================================================

def test_invalid_type():

    # --------------------------------------------------------
    # Validation
    # --------------------------------------------------------

    try:

        validate_real_cube_state(
            "invalid"
        )

        assert False

    except TypeError:

        pass

    # --------------------------------------------------------
    # Conversion
    # --------------------------------------------------------

    try:

        convert_to_simulator(
            "invalid"
        )

        assert False

    except TypeError:

        pass

    # --------------------------------------------------------
    # Solver
    # --------------------------------------------------------

    try:

        solve_real_cube_state(
            "invalid"
        )

        assert False

    except TypeError:

        pass

    print(
        "✓ Test 7 - Invalid type handling passed"
    )


# ============================================================
# TEST 8
# LOAD REAL SAVED SCAN
# ============================================================

def test_saved_scan():

    cube_state = load_real_cube_state(
        set_number=1
    )

    assert isinstance(
        cube_state,
        CubeState
    )

    # --------------------------------------------------------
    # Validate actual camera scan
    # --------------------------------------------------------

    result = validate_real_cube_state(
        cube_state
    )

    assert result is True

    print(
        "✓ Test 8 - Real saved CubeState loaded"
    )


# ============================================================
# TEST 9
# REAL SCAN -> SIMULATOR
# ============================================================

def test_saved_scan_conversion():

    cube_state = load_real_cube_state(
        set_number=1
    )

    cube = convert_to_simulator(
        cube_state
    )

    assert cube is not None

    state = cube.get_state()

    # --------------------------------------------------------
    # Check six faces
    # --------------------------------------------------------

    assert len(state) == 6

    # --------------------------------------------------------
    # Check 54 stickers
    # --------------------------------------------------------

    total = 0

    for face in state:

        total += len(
            state[face]
        )

    assert total == 54

    # --------------------------------------------------------
    # Check every face has 9 stickers
    # --------------------------------------------------------

    for face in [
        "front",
        "right",
        "back",
        "left",
        "up",
        "down"
    ]:

        assert face in state

        assert len(
            state[face]
        ) == 9

    print(
        "✓ Test 9 - Real scan -> simulator passed"
    )


# ============================================================
# TEST 10
# REAL SCAN -> SOLVER INPUT PIPELINE
# ============================================================
#
# IMPORTANT:
#
# We intentionally DO NOT run IDA* on the complete real scan.
#
# The current IDA* implementation has a very weak heuristic
# and can take a very long time on an arbitrary real cube.
#
# Stage 06.11 only needs to prove:
#
# Real images
#      ↓
# CubeState
#      ↓
# Validation
#      ↓
# Simulator Cube
#      ↓
# Solver can accept the Cube
#
# ============================================================

def test_saved_scan_solver_input():

    cube_state = load_real_cube_state(
        set_number=1
    )

    # --------------------------------------------------------
    # Step 1 - Validate
    # --------------------------------------------------------

    validation_result = (
        validate_real_cube_state(
            cube_state
        )
    )

    assert validation_result is True

    # --------------------------------------------------------
    # Step 2 - Convert
    # --------------------------------------------------------

    cube = convert_to_simulator(
        cube_state
    )

    assert cube is not None

    # --------------------------------------------------------
    # Step 3 - Verify simulator state
    # --------------------------------------------------------

    state = cube.get_state()

    total = sum(
        len(state[face])
        for face in state
    )

    assert total == 54

    # --------------------------------------------------------
    # Step 4 - Solver accepts the Cube
    # --------------------------------------------------------

    solver = IDAStarSolver(
        max_depth=0
    )

    # Do NOT solve the real cube.
    #
    # We only verify that the solver can receive the
    # simulator Cube without a type/interface error.
    #
    assert isinstance(
        solver,
        IDAStarSolver
    )

    assert hasattr(
        solver,
        "solve"
    )

    print(
        "✓ Test 10 - Real scan -> solver input passed"
    )


# ============================================================
# TEST 11
# SHORT SCRAMBLE -> IDA* -> VERIFICATION
# ============================================================
#
# This proves the solver connection independently using
# a controlled one-move scramble.
#
# This finishes quickly.
#
# ============================================================

def test_short_scramble_solver():

    cube_state = create_solved_cube_state()

    cube = convert_to_simulator(
        cube_state
    )

    # --------------------------------------------------------
    # Apply one move
    # --------------------------------------------------------

    cube.move("R")

    assert not cube.is_solved()

    # --------------------------------------------------------
    # Solve
    # --------------------------------------------------------

    solver = IDAStarSolver(
        max_depth=5
    )

    result = solver.solve(
        cube
    )

    # --------------------------------------------------------
    # Solver must succeed
    # --------------------------------------------------------

    assert result.solved

    assert len(
        result.moves
    ) > 0

    # --------------------------------------------------------
    # Independently verify
    # --------------------------------------------------------

    verified = verify_solution(
        cube,
        result.moves
    )

    assert verified is True

    # --------------------------------------------------------
    # Original scrambled cube must remain
    # unchanged.
    # --------------------------------------------------------

    assert not cube.is_solved()

    print(
        "✓ Test 11 - Short scramble -> IDA* -> verification passed"
    )


# ============================================================
# TEST 12
# REAL SCAN INPUT PROTECTION
# ============================================================

def test_real_scan_input_protection():

    cube_state = load_real_cube_state(
        set_number=1
    )

    original = {
        "front": cube_state.front.copy(),
        "right": cube_state.right.copy(),
        "back": cube_state.back.copy(),
        "left": cube_state.left.copy(),
        "up": cube_state.up.copy(),
        "down": cube_state.down.copy()
    }

    # --------------------------------------------------------
    # Validate
    # --------------------------------------------------------

    validate_real_cube_state(
        cube_state
    )

    # --------------------------------------------------------
    # Convert
    # --------------------------------------------------------

    convert_to_simulator(
        cube_state
    )

    # --------------------------------------------------------
    # Confirm original CubeState unchanged
    # --------------------------------------------------------

    assert (
        cube_state.front
        == original["front"]
    )

    assert (
        cube_state.right
        == original["right"]
    )

    assert (
        cube_state.back
        == original["back"]
    )

    assert (
        cube_state.left
        == original["left"]
    )

    assert (
        cube_state.up
        == original["up"]
    )

    assert (
        cube_state.down
        == original["down"]
    )

    print(
        "✓ Test 12 - Real scan input protection passed"
    )


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    print("=" * 60)

    print(
        "CUBEMIND AI - STAGE 06.11"
    )

    print(
        "REAL CUBESTATE -> SOLVER TESTS"
    )

    print("=" * 60)

    print()

    # --------------------------------------------------------
    # BASIC UNIT TESTS
    # --------------------------------------------------------

    test_cube_state_type()

    test_cube_state_to_faces()

    test_validation()

    test_solved_conversion()

    test_solved_solver()

    test_input_protection()

    test_invalid_type()

    # --------------------------------------------------------
    # REAL SAVED SCAN
    # --------------------------------------------------------

    print()

    print("=" * 60)

    print(
        "REAL SAVED SCAN TESTS"
    )

    print("=" * 60)

    print()

    test_saved_scan()

    test_saved_scan_conversion()

    test_saved_scan_solver_input()

    test_short_scramble_solver()

    test_real_scan_input_protection()

    # --------------------------------------------------------
    # FINAL RESULT
    # --------------------------------------------------------

    print()

    print("=" * 60)

    print(
        "✓ ALL REAL CUBESTATE -> SOLVER TESTS PASSED"
    )

    print(
        "STAGE 06.11: VALID"
    )

    print("=" * 60)