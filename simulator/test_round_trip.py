# ============================================================
# CubeMind AI
# Stage 05.12 - Final Simulator ↔ CubeState Round-Trip Test
# ============================================================

import random

from cube_state.state import CubeState

from simulator.cube import Cube

from simulator.state_mapper import (
    cube_state_to_simulator_state,
    cube_state_to_cube
)


# ============================================================
# FIXED COLOR MAPPING
# ============================================================
#
# This represents the physical cube used by CubeMind AI:
#
# Simulator face → Real cube color
#
# F → Y
# R → G
# B → W
# L → B
# U → R
# D → O
#
# This is the reverse of Stage 05.11 mapping.
# ============================================================

FACE_TO_COLOR = {
    "F": "Y",
    "R": "G",
    "B": "W",
    "L": "B",
    "U": "R",
    "D": "O"
}


# ============================================================
# SIMULATOR STATE → CUBESTATE
# ============================================================

def simulator_state_to_cube_state(
    simulator_state
):
    """
    Convert simulator face symbols into
    CubeState color representation.
    """

    colors = {}

    face_mapping = {
        "front": "F",
        "right": "R",
        "back": "B",
        "left": "L",
        "up": "U",
        "down": "D"
    }

    for face_name, symbol in face_mapping.items():

        if face_name not in simulator_state:

            raise ValueError(
                f"Missing simulator face: "
                f"{face_name}"
            )

        stickers = simulator_state[
            face_name
        ]

        if len(stickers) != 9:

            raise ValueError(
                f"{face_name} must contain "
                f"exactly 9 stickers."
            )

        converted = []

        for sticker in stickers:

            if sticker not in FACE_TO_COLOR:

                raise ValueError(
                    f"Unknown simulator "
                    f"symbol: {sticker}"
                )

            converted.append(
                FACE_TO_COLOR[sticker]
            )

        colors[face_name] = converted

    return CubeState(

        front=colors["front"],

        right=colors["right"],

        back=colors["back"],

        left=colors["left"],

        up=colors["up"],

        down=colors["down"]
    )


# ============================================================
# COMPARE TWO SIMULATOR STATES
# ============================================================

def states_equal(
    state_a,
    state_b
):
    """
    Compare all 54 stickers.
    """

    faces = [
        "front",
        "right",
        "back",
        "left",
        "up",
        "down"
    ]

    for face in faces:

        if state_a[face] != state_b[face]:

            return False

    return True


# ============================================================
# COUNT SIMULATOR SYMBOLS
# ============================================================

def count_symbols(
    simulator_state
):
    """
    Count F/R/B/L/U/D stickers.
    """

    counts = {
        "F": 0,
        "R": 0,
        "B": 0,
        "L": 0,
        "U": 0,
        "D": 0
    }

    for face in simulator_state.values():

        for sticker in face:

            if sticker not in counts:

                raise ValueError(
                    f"Invalid simulator "
                    f"symbol: {sticker}"
                )

            counts[sticker] += 1

    return counts


# ============================================================
# TEST 1
# BASIC ROUND TRIP
# ============================================================

def test_basic_round_trip():

    print()
    print(
        "Testing basic simulator → "
        "CubeState → simulator round-trip..."
    )

    cube = Cube()

    sequence = (
        "R U R' U' F R2 D B2"
    )

    print(
        f"Scramble: {sequence}"
    )

    cube.execute_sequence(
        sequence
    )

    original_state = cube.get_state()

    # --------------------------------------------------------
    # Simulator → CubeState
    # --------------------------------------------------------

    cube_state = (
        simulator_state_to_cube_state(
            original_state
        )
    )

    # --------------------------------------------------------
    # CubeState → Simulator
    # --------------------------------------------------------

    reconstructed_cube = Cube()

    cube_state_to_cube(
        cube_state,
        reconstructed_cube
    )

    reconstructed_state = (
        reconstructed_cube.get_state()
    )

    # --------------------------------------------------------
    # Compare
    # --------------------------------------------------------

    if not states_equal(
        original_state,
        reconstructed_state
    ):

        print(
            "✗ Basic round-trip failed"
        )

        return False

    print(
        "✓ Basic round-trip preserved "
        "all 54 stickers"
    )

    return True


# ============================================================
# TEST 2
# SOLVED CUBE ROUND TRIP
# ============================================================

def test_solved_round_trip():

    print()
    print(
        "Testing solved cube round-trip..."
    )

    cube = Cube()

    original_state = cube.get_state()

    cube_state = (
        simulator_state_to_cube_state(
            original_state
        )
    )

    reconstructed_cube = Cube()

    cube_state_to_cube(
        cube_state,
        reconstructed_cube
    )

    reconstructed_state = (
        reconstructed_cube.get_state()
    )

    if not states_equal(
        original_state,
        reconstructed_state
    ):

        print(
            "✗ Solved round-trip failed"
        )

        return False

    if not reconstructed_cube.is_solved():

        print(
            "✗ Reconstructed cube is not solved"
        )

        return False

    print(
        "✓ Solved cube round-trip correct"
    )

    return True


# ============================================================
# TEST 3
# STICKER COUNT
# ============================================================

def test_sticker_counts():

    print()
    print(
        "Testing simulator sticker counts..."
    )

    cube = Cube()

    sequence = (
        "R U F L D B R2 U2 F' D' L2"
    )

    cube.execute_sequence(
        sequence
    )

    state = cube.get_state()

    counts = count_symbols(
        state
    )

    print(
        f"Symbol counts: {counts}"
    )

    expected = {
        "F": 9,
        "R": 9,
        "B": 9,
        "L": 9,
        "U": 9,
        "D": 9
    }

    if counts != expected:

        print(
            "✗ Sticker counts incorrect"
        )

        print(
            f"Expected: {expected}"
        )

        return False

    print(
        "✓ All six symbols occur exactly "
        "9 times"
    )

    return True


# ============================================================
# TEST 4
# MULTIPLE SCRAMBLES
# ============================================================

def test_random_round_trips(
    number_of_tests=100
):

    print()
    print(
        "Testing random simulator ↔ "
        "CubeState round-trips..."
    )

    random.seed(42)

    lengths = [
        1,
        5,
        10,
        20,
        30,
        50,
        100
    ]

    total_tests = 0

    for length in lengths:

        print()
        print(
            f"Testing scramble length: "
            f"{length}"
        )

        for _ in range(
            number_of_tests
        ):

            cube = Cube()

            sequence = (
                cube.generate_scramble(
                    length
                )
            )

            cube.execute_sequence(
                sequence
            )

            original_state = (
                cube.get_state()
            )

            # ------------------------------------------------
            # Simulator → CubeState
            # ------------------------------------------------

            cube_state = (
                simulator_state_to_cube_state(
                    original_state
                )
            )

            # ------------------------------------------------
            # CubeState → Simulator
            # ------------------------------------------------

            reconstructed_cube = Cube()

            cube_state_to_cube(
                cube_state,
                reconstructed_cube
            )

            reconstructed_state = (
                reconstructed_cube.get_state()
            )

            # ------------------------------------------------
            # Compare
            # ------------------------------------------------

            if not states_equal(
                original_state,
                reconstructed_state
            ):

                print()
                print(
                    "✗ Random round-trip failed"
                )

                print(
                    f"Length: {length}"
                )

                print(
                    f"Sequence: {sequence}"
                )

                return False

            total_tests += 1

    print()
    print(
        f"✓ {total_tests} random "
        "round-trips passed"
    )

    return True


# ============================================================
# TEST 5
# CUBESTATE COLORS
# ============================================================

def test_color_integrity():

    print()
    print(
        "Testing CubeState color integrity..."
    )

    cube = Cube()

    sequence = (
        "R U R' U' F B L D "
        "R2 U2 F2 B2 L2 D2"
    )

    cube.execute_sequence(
        sequence
    )

    simulator_state = (
        cube.get_state()
    )

    cube_state = (
        simulator_state_to_cube_state(
            simulator_state
        )
    )

    all_colors = (
        cube_state.all_stickers()
    )

    color_counts = {}

    for color in all_colors:

        color_counts[color] = (
            color_counts.get(
                color,
                0
            ) + 1
        )

    print(
        f"Color counts: {color_counts}"
    )

    expected = {
        "Y": 9,
        "G": 9,
        "W": 9,
        "B": 9,
        "R": 9,
        "O": 9
    }

    if color_counts != expected:

        print(
            "✗ Color counts incorrect"
        )

        print(
            f"Expected: {expected}"
        )

        return False

    print(
        "✓ All six colors occur exactly "
        "9 times"
    )

    return True


# ============================================================
# TEST 6
# FACE CENTER INTEGRITY
# ============================================================

def test_center_integrity():

    print()
    print(
        "Testing center sticker integrity..."
    )

    cube = Cube()

    sequence = (
        "R U F L D B "
        "R' U' F' L' D' B'"
    )

    cube.execute_sequence(
        sequence
    )

    cube_state = (
        simulator_state_to_cube_state(
            cube.get_state()
        )
    )

    centers = {

        "front": cube_state.front[4],

        "right": cube_state.right[4],

        "back": cube_state.back[4],

        "left": cube_state.left[4],

        "up": cube_state.up[4],

        "down": cube_state.down[4]
    }

    print(
        f"Centers: {centers}"
    )

    expected = {

        "front": "Y",

        "right": "G",

        "back": "W",

        "left": "B",

        "up": "R",

        "down": "O"
    }

    if centers != expected:

        print(
            "✗ Center colors changed"
        )

        print(
            f"Expected: {expected}"
        )

        return False

    print(
        "✓ Center colors preserved"
    )

    return True


# ============================================================
# TEST 7
# CONVERSION AFTER RANDOM SCRAMBLE
# ============================================================

def test_random_scramble_properties():

    print()
    print(
        "Testing random scramble state "
        "properties..."
    )

    random.seed(123)

    for test_number in range(1, 51):

        cube = Cube()

        sequence = cube.generate_scramble(
            20
        )

        cube.execute_sequence(
            sequence
        )

        state = cube.get_state()

        counts = count_symbols(
            state
        )

        expected = {
            "F": 9,
            "R": 9,
            "B": 9,
            "L": 9,
            "U": 9,
            "D": 9
        }

        if counts != expected:

            print()
            print(
                f"✗ Failed random test "
                f"{test_number}"
            )

            print(
                f"Sequence: {sequence}"
            )

            print(
                f"Counts: {counts}"
            )

            return False

    print(
        "✓ 50 random states preserved "
        "valid sticker counts"
    )

    return True


# ============================================================
# TEST 8
# INVALID STATE DETECTION
# ============================================================

def test_invalid_simulator_symbol():

    print()
    print(
        "Testing invalid simulator "
        "symbol detection..."
    )

    cube = Cube()

    state = cube.get_state()

    state["front"][0] = "X"

    try:

        simulator_state_to_cube_state(
            state
        )

        print(
            "✗ Invalid symbol accepted"
        )

        return False

    except ValueError:

        print(
            "✓ Invalid symbol rejected"
        )

        return True


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 65)

    print(
        "CubeMind AI - Final Simulator "
        "Round-Trip Validation"
    )

    print(
        "Stage 05.12"
    )

    print("=" * 65)

    all_passed = True

    # --------------------------------------------------------
    # TEST 1
    # --------------------------------------------------------

    if not test_basic_round_trip():

        all_passed = False

    # --------------------------------------------------------
    # TEST 2
    # --------------------------------------------------------

    if not test_solved_round_trip():

        all_passed = False

    # --------------------------------------------------------
    # TEST 3
    # --------------------------------------------------------

    if not test_sticker_counts():

        all_passed = False

    # --------------------------------------------------------
    # TEST 4
    # --------------------------------------------------------

    if not test_random_round_trips():

        all_passed = False

    # --------------------------------------------------------
    # TEST 5
    # --------------------------------------------------------

    if not test_color_integrity():

        all_passed = False

    # --------------------------------------------------------
    # TEST 6
    # --------------------------------------------------------

    if not test_center_integrity():

        all_passed = False

    # --------------------------------------------------------
    # TEST 7
    # --------------------------------------------------------

    if not test_random_scramble_properties():

        all_passed = False

    # --------------------------------------------------------
    # TEST 8
    # --------------------------------------------------------

    if not test_invalid_simulator_symbol():

        all_passed = False

    # ========================================================
    # FINAL RESULT
    # ========================================================

    print()
    print("=" * 65)

    print(
        "STAGE 05.12 FINAL RESULT"
    )

    print("=" * 65)

    if all_passed:

        print()
        print(
            "✓ ALL STAGE 05.12 TESTS PASSED"
        )

        print()
        print(
            "✓ Solved cube round-trip working"
        )

        print(
            "✓ Scrambled cube round-trip working"
        )

        print(
            "✓ All 54 stickers preserved"
        )

        print(
            "✓ Six symbols preserved"
        )

        print(
            "✓ Six colors preserved"
        )

        print(
            "✓ Each symbol occurs exactly 9 times"
        )

        print(
            "✓ Center stickers preserved"
        )

        print(
            "✓ Random round-trip tests passed"
        )

        print(
            "✓ Invalid symbols rejected"
        )

        print()
        print(
            "STAGE 05.12: VALID"
        )

        print()
        print(
            "STAGE 05: SIMULATOR COMPLETE"
        )

    else:

        print()
        print(
            "✗ STAGE 05.12 FAILED"
        )

        print()
        print(
            "Do not proceed to Stage 06."
        )


# ============================================================
# RUN
# ============================================================

if __name__ == "__main__":

    main()