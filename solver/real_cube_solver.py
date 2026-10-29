# ============================================================
# CubeMind AI
# Stage 06.11 - Real CubeState -> Solver
# ============================================================

from cube_state.converter import load_cube_set
from cube_state.state import CubeState

from validation.validator import validate_cube

from simulator.cube import Cube

from simulator.state_mapper import (
    cube_state_to_cube
)

from solver.solver import IDAStarSolver

from solver.verifier import (
    verify_solution
)


# ============================================================
# FACE NAMES
# ============================================================

FACE_NAMES = [
    "front",
    "right",
    "back",
    "left",
    "up",
    "down"
]


# ============================================================
# LOAD REAL CUBE STATE
# ============================================================

def load_real_cube_state(
    set_number=1
):
    """
    Load a real CubeState from saved images.
    """

    cube_state = load_cube_set()

    if not isinstance(
        cube_state,
        CubeState
    ):
        raise TypeError(
            "load_cube_set() did not return "
            "a CubeState object."
        )

    return cube_state


# ============================================================
# CONVERT CUBESTATE TO VALIDATOR FORMAT
# ============================================================

def cube_state_to_faces(
    cube_state
):
    """
    Convert CubeState object into the dictionary
    format expected by validation.validate_cube().
    """

    if not isinstance(
        cube_state,
        CubeState
    ):
        raise TypeError(
            "Expected CubeState object."
        )

    faces = {}

    for face_name in FACE_NAMES:

        faces[face_name] = getattr(
            cube_state,
            face_name
        ).copy()

    return faces


# ============================================================
# VALIDATE REAL CUBE STATE
# ============================================================

def validate_real_cube_state(
    cube_state
):
    """
    Validate a CubeState using the existing
    Stage 04 validator.
    """

    if not isinstance(
        cube_state,
        CubeState
    ):
        raise TypeError(
            "Expected CubeState object."
        )

    faces = cube_state_to_faces(
        cube_state
    )

    result = validate_cube(
        faces
    )

    return result


# ============================================================
# CONVERT REAL STATE TO SIMULATOR
# ============================================================

def convert_to_simulator(
    cube_state
):
    """
    Convert CubeState into simulator Cube.
    """

    if not isinstance(
        cube_state,
        CubeState
    ):
        raise TypeError(
            "Expected CubeState object."
        )

    cube = Cube()

    cube_state_to_cube(
        cube_state,
        cube
    )

    return cube


# ============================================================
# SOLVE REAL CUBE STATE
# ============================================================

def solve_real_cube_state(
    cube_state,
    max_depth=10
):
    """
    Complete pipeline:

        CubeState
            ↓
        Validation
            ↓
        Simulator Cube
            ↓
        IDA*
            ↓
        Verification
    """

    if not isinstance(
        cube_state,
        CubeState
    ):
        raise TypeError(
            "Expected CubeState object."
        )

    # --------------------------------------------------------
    # 1. VALIDATE
    # --------------------------------------------------------

    validation_result = (
        validate_real_cube_state(
            cube_state
        )
    )

    if validation_result is not True:

        raise ValueError(
            "Real CubeState failed validation."
        )

    # --------------------------------------------------------
    # 2. CONVERT TO SIMULATOR
    # --------------------------------------------------------

    cube = convert_to_simulator(
        cube_state
    )

    # --------------------------------------------------------
    # 3. CHECK SOLVED
    # --------------------------------------------------------

    if cube.is_solved():

        from solver.result import SolverResult

        result = SolverResult(
            solved=True,
            moves=[],
            nodes_expanded=0,
            algorithm="IDA*"
        )

        return {
            "cube_state": cube_state,
            "cube": cube,
            "result": result,
            "verified": True,
            "validation": validation_result
        }

    # --------------------------------------------------------
    # 4. RUN IDA*
    # --------------------------------------------------------

    solver = IDAStarSolver(
        max_depth=max_depth
    )

    result = solver.solve(
        cube
    )

    # --------------------------------------------------------
    # 5. VERIFY SOLUTION
    # --------------------------------------------------------

    verified = False

    if result.solved:

        verified = verify_solution(
            cube,
            result.moves
        )

    # --------------------------------------------------------
    # 6. RETURN RESULT
    # --------------------------------------------------------

    return {
        "cube_state": cube_state,
        "cube": cube,
        "result": result,
        "verified": verified,
        "validation": validation_result
    }


# ============================================================
# LOAD SAVED SCAN + SOLVE
# ============================================================

def solve_saved_cube(
    set_number=1,
    max_depth=10
):
    """
    Load a saved camera scan and send it
    through the complete solver pipeline.
    """

    cube_state = load_real_cube_state(
        set_number
    )

    return solve_real_cube_state(
        cube_state,
        max_depth=max_depth
    )


# ============================================================
# PRINT RESULT
# ============================================================

def print_solver_result(
    result_data
):

    result = result_data["result"]

    print()
    print("=" * 60)
    print("CUBEMIND AI - REAL CUBE SOLVER")
    print("=" * 60)

    print()

    print(
        f"Algorithm          : "
        f"{result.algorithm}"
    )

    print(
        f"Solved             : "
        f"{result.solved}"
    )

    print(
        f"Verified           : "
        f"{result_data['verified']}"
    )

    print(
        f"Nodes expanded     : "
        f"{result.nodes_expanded}"
    )

    print(
        f"Move count         : "
        f"{result.move_count}"
    )

    print(
        f"Solution            : "
        f"{result.solution}"
    )

    print()

    print(
        f"Simulator solved   : "
        f"{result_data['cube'].is_solved()}"
    )

    print(
        f"Validation result  : "
        f"{result_data['validation']}"
    )

    print()

    print("=" * 60)


# ============================================================
# COMMAND-LINE EXECUTION
# ============================================================

if __name__ == "__main__":

    print("=" * 60)

    print(
        "CUBEMIND AI - STAGE 06.11"
    )

    print(
        "REAL CUBESTATE -> SOLVER"
    )

    print("=" * 60)

    print()

    print(
        "Loading saved scan set 01..."
    )

    data = solve_saved_cube(
        set_number=1,
        max_depth=10
    )

    print_solver_result(
        data
    )