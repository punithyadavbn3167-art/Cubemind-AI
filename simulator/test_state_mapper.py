# ============================================================
# CubeMind AI
# Stage 05.11 - CubeState → Simulator Mapping Test
# ============================================================


from cube_state.state import CubeState

from simulator.cube import Cube

from simulator.state_mapper import (
    create_color_mapping,
    cube_state_to_simulator_state,
    cube_state_to_cube
)


# ============================================================
# CREATE TEST CUBE STATE
# ============================================================

def create_test_state():

    return CubeState(

        front=[
            "Y", "Y", "Y",
            "Y", "Y", "Y",
            "Y", "Y", "Y"
        ],

        right=[
            "G", "G", "G",
            "G", "G", "G",
            "G", "G", "G"
        ],

        back=[
            "W", "W", "W",
            "W", "W", "W",
            "W", "W", "W"
        ],

        left=[
            "B", "B", "B",
            "B", "B", "B",
            "B", "B", "B"
        ],

        up=[
            "R", "R", "R",
            "R", "R", "R",
            "R", "R", "R"
        ],

        down=[
            "O", "O", "O",
            "O", "O", "O",
            "O", "O", "O"
        ]
    )


# ============================================================
# TEST 1
# COLOR MAPPING
# ============================================================

def test_color_mapping():

    print()
    print(
        "Testing color → simulator mapping..."
    )

    cube_state = create_test_state()

    mapping = create_color_mapping(
        cube_state
    )

    print(
        f"Mapping: {mapping}"
    )

    expected = {
        "Y": "F",
        "G": "R",
        "W": "B",
        "B": "L",
        "R": "U",
        "O": "D"
    }

    if mapping != expected:

        print(
            "✗ Color mapping incorrect"
        )

        print(
            f"Expected: {expected}"
        )

        print(
            f"Received: {mapping}"
        )

        return False

    print(
        "✓ Color mapping correct"
    )

    return True


# ============================================================
# TEST 2
# STATE CONVERSION
# ============================================================

def test_state_conversion():

    print()
    print(
        "Testing CubeState → "
        "Simulator state..."
    )

    cube_state = create_test_state()

    simulator_state = (
        cube_state_to_simulator_state(
            cube_state
        )
    )

    print()

    for face, stickers in simulator_state.items():

        print(
            f"{face.upper():6}: "
            f"{stickers}"
        )

    expected_faces = {

        "front": ["F"] * 9,

        "right": ["R"] * 9,

        "back": ["B"] * 9,

        "left": ["L"] * 9,

        "up": ["U"] * 9,

        "down": ["D"] * 9
    }

    if simulator_state != expected_faces:

        print()
        print(
            "✗ Simulator state incorrect"
        )

        return False

    print()
    print(
        "✓ CubeState converted correctly"
    )

    return True


# ============================================================
# TEST 3
# CONVERTED SOLVED CUBE
# ============================================================

def test_converted_solved_cube():

    print()
    print(
        "Testing converted solved cube..."
    )

    cube_state = create_test_state()

    cube = Cube()

    cube_state_to_cube(
        cube_state,
        cube
    )

    if not cube.is_solved():

        print(
            "✗ Converted cube is not solved"
        )

        return False

    print(
        "✓ Converted cube is solved"
    )

    return True


# ============================================================
# TEST 4
# MOVE AFTER CONVERSION
# ============================================================

def test_move_after_conversion():

    print()
    print(
        "Testing simulator after conversion..."
    )

    cube_state = create_test_state()

    cube = Cube()

    cube_state_to_cube(
        cube_state,
        cube
    )

    original = cube.get_state()

    # --------------------------------------------------------
    # Apply R
    # --------------------------------------------------------

    cube.move("R")

    if cube.is_solved():

        print(
            "✗ R move did not change cube"
        )

        return False

    # --------------------------------------------------------
    # Apply R'
    # --------------------------------------------------------

    cube.move("R'")

    if cube.get_state() != original:

        print(
            "✗ R + R' did not restore cube"
        )

        return False

    print(
        "✓ Simulator works after conversion"
    )

    return True


# ============================================================
# TEST 5
# SEQUENCE AFTER CONVERSION
# ============================================================

def test_sequence_after_conversion():

    print()
    print(
        "Testing sequence after conversion..."
    )

    cube_state = create_test_state()

    cube = Cube()

    cube_state_to_cube(
        cube_state,
        cube
    )

    original = cube.get_state()

    sequence = (
        "R U R' U' F R2 D B2"
    )

    print(
        f"Sequence: {sequence}"
    )

    cube.execute_sequence(
        sequence
    )

    if cube.get_state() == original:

        print(
            "✗ Sequence did not change cube"
        )

        return False

    # --------------------------------------------------------
    # Inverse sequence
    # --------------------------------------------------------

    inverse = (
        "B2 D' R2 F' U R U' R'"
    )

    print(
        f"Inverse: {inverse}"
    )

    cube.execute_sequence(
        inverse
    )

    if cube.get_state() != original:

        print(
            "✗ Sequence inverse failed"
        )

        return False

    print(
        "✓ Sequence + inverse restored cube"
    )

    return True


# ============================================================
# TEST 6
# DUPLICATE CENTERS
# ============================================================

def test_duplicate_centers():

    print()
    print(
        "Testing duplicate center detection..."
    )

    cube_state = CubeState(

        front=["Y"] * 9,

        right=["Y"] * 9,

        back=["W"] * 9,

        left=["B"] * 9,

        up=["R"] * 9,

        down=["O"] * 9
    )

    try:

        create_color_mapping(
            cube_state
        )

        print(
            "✗ Duplicate center accepted"
        )

        return False

    except ValueError:

        print(
            "✓ Duplicate center rejected"
        )

        return True


# ============================================================
# TEST 7
# UNKNOWN CENTER
# ============================================================

def test_unknown_center():

    print()
    print(
        "Testing unknown center detection..."
    )

    cube_state = CubeState(

        front=["?"] * 9,

        right=["G"] * 9,

        back=["W"] * 9,

        left=["B"] * 9,

        up=["R"] * 9,

        down=["O"] * 9
    )

    try:

        create_color_mapping(
            cube_state
        )

        print(
            "✗ Unknown center accepted"
        )

        return False

    except ValueError:

        print(
            "✓ Unknown center rejected"
        )

        return True


# ============================================================
# TEST 8
# WRONG TYPE
# ============================================================

def test_wrong_type():

    print()
    print(
        "Testing invalid object type..."
    )

    cube = Cube()

    try:

        cube_state_to_simulator_state(
            cube
        )

        print(
            "✗ Invalid object accepted"
        )

        return False

    except TypeError:

        print(
            "✓ Invalid object rejected"
        )

        return True


# ============================================================
# MAIN TEST RUNNER
# ============================================================

def main():

    print("=" * 60)

    print(
        "CubeMind AI - State Mapper Test"
    )

    print(
        "Stage 05.11 - CubeState → Simulator"
    )

    print("=" * 60)

    all_passed = True

    # --------------------------------------------------------
    # Test 1
    # --------------------------------------------------------

    if not test_color_mapping():

        all_passed = False

    # --------------------------------------------------------
    # Test 2
    # --------------------------------------------------------

    if not test_state_conversion():

        all_passed = False

    # --------------------------------------------------------
    # Test 3
    # --------------------------------------------------------

    if not test_converted_solved_cube():

        all_passed = False

    # --------------------------------------------------------
    # Test 4
    # --------------------------------------------------------

    if not test_move_after_conversion():

        all_passed = False

    # --------------------------------------------------------
    # Test 5
    # --------------------------------------------------------

    if not test_sequence_after_conversion():

        all_passed = False

    # --------------------------------------------------------
    # Test 6
    # --------------------------------------------------------

    if not test_duplicate_centers():

        all_passed = False

    # --------------------------------------------------------
    # Test 7
    # --------------------------------------------------------

    if not test_unknown_center():

        all_passed = False

    # --------------------------------------------------------
    # Test 8
    # --------------------------------------------------------

    if not test_wrong_type():

        all_passed = False

    # ========================================================
    # FINAL RESULT
    # ========================================================

    print()

    print("=" * 60)

    print(
        "STATE MAPPER TEST RESULT"
    )

    print("=" * 60)

    if all_passed:

        print()

        print(
            "✓ ALL STATE MAPPER TESTS PASSED"
        )

        print()

        print(
            "✓ Color → face mapping working"
        )

        print(
            "✓ CubeState conversion working"
        )

        print(
            "✓ Simulator state creation working"
        )

        print(
            "✓ Converted cube working"
        )

        print(
            "✓ Moves after conversion working"
        )

        print(
            "✓ Sequences after conversion working"
        )

        print(
            "✓ Duplicate centers rejected"
        )

        print(
            "✓ Unknown centers rejected"
        )

        print(
            "✓ Invalid object types rejected"
        )

        print()

        print(
            "STAGE 05.11: VALID"
        )

    else:

        print()

        print(
            "✗ STATE MAPPER TEST FAILED"
        )


# ============================================================
# RUN
# ============================================================

if __name__ == "__main__":

    main()