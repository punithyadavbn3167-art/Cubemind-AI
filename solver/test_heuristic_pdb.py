# ============================================================
# CubeMind AI
# Stage 06.17B
# Corner Pattern Database Heuristic Tests
# ============================================================

from simulator.cube import Cube

from solver.heuristic import (
    simple_heuristic,
    optimized_heuristic,
    stronger_heuristic,
    corner_permutation_heuristic,
    heuristic_info,
    compare_heuristics
)


# ============================================================
# HELPERS
# ============================================================

def assert_equal(actual, expected, message):

    if actual != expected:
        raise AssertionError(
            f"{message}\n"
            f"Expected: {expected}\n"
            f"Actual:   {actual}"
        )


def assert_true(condition, message):

    if not condition:
        raise AssertionError(message)


# ============================================================
# TEST 1
# ============================================================

def test_solved_cube():

    cube = Cube()

    h = stronger_heuristic(cube)
    pdb_h = corner_permutation_heuristic(cube)

    assert_equal(
        h,
        0,
        "Solved cube stronger heuristic must be 0."
    )

    assert_equal(
        pdb_h,
        0,
        "Solved cube corner PDB must be 0."
    )

    print("✓ Test 1 - Solved cube")


# ============================================================
# TEST 2
# ============================================================

def test_one_move_states():

    moves = [
        "U", "U2", "U'",
        "D", "D2", "D'",
        "R", "R2", "R'",
        "L", "L2", "L'",
        "F", "F2", "F'",
        "B", "B2", "B'"
    ]

    for move in moves:

        cube = Cube()
        cube.move(move)

        h = stronger_heuristic(cube)
        pdb_h = corner_permutation_heuristic(cube)

        assert_true(
            h >= 1,
            f"Heuristic too small for {move}."
        )

        assert_true(
            pdb_h >= 1,
            f"Corner PDB too small for {move}."
        )

    print(
        "✓ Test 2 - All 18 one-move states"
    )


# ============================================================
# TEST 3
# ============================================================

def test_two_move_states():

    scrambles = [
        "R U",
        "F R",
        "U L",
        "D B",
        "R F",
        "L D",
        "B U",
        "F D"
    ]

    for scramble in scrambles:

        cube = Cube()
        cube.execute_sequence(scramble)

        h = stronger_heuristic(cube)

        assert_true(
            h >= 1,
            f"Invalid heuristic for {scramble}."
        )

    print("✓ Test 3 - Two-move states")


# ============================================================
# TEST 4
# ============================================================

def test_double_moves():

    for move in [
        "U2",
        "D2",
        "R2",
        "L2",
        "F2",
        "B2"
    ]:

        cube = Cube()
        cube.move(move)

        pdb_h = corner_permutation_heuristic(cube)

        assert_true(
            pdb_h >= 1,
            f"PDB failed on {move}."
        )

    print("✓ Test 4 - Double moves")


# ============================================================
# TEST 5
# ============================================================

def test_stronger_never_weaker():

    scrambles = [
        "R",
        "U",
        "F",
        "L D",
        "R U",
        "F R U",
        "R U F L",
        "D B R U",
        "R U F R'",
        "L D B L'"
    ]

    for scramble in scrambles:

        cube = Cube()
        cube.execute_sequence(scramble)

        old_h = optimized_heuristic(cube)
        new_h = stronger_heuristic(cube)

        assert_true(
            new_h >= old_h,
            (
                f"Stage 06.17B heuristic became "
                f"weaker for {scramble}: "
                f"{new_h} < {old_h}"
            )
        )

    print(
        "✓ Test 5 - Stronger heuristic never weaker"
    )


# ============================================================
# TEST 6
# ============================================================

def test_pdb_information():

    cube = Cube()

    cube.execute_sequence(
        "R U F L D B"
    )

    info = heuristic_info(cube)

    required = [
        "misplaced_stickers",
        "misplaced_corners",
        "misplaced_edges",
        "sticker_lower_bound",
        "corner_lower_bound",
        "edge_lower_bound",
        "corner_pdb_bound",
        "combined_lower_bound"
    ]

    for key in required:

        assert_true(
            key in info,
            f"Missing heuristic component: {key}"
        )

    print(
        "✓ Test 6 - Heuristic component report"
    )


# ============================================================
# TEST 7
# ============================================================

def test_combined_is_maximum():

    cube = Cube()

    cube.execute_sequence(
        "R U F R' U' F'"
    )

    info = heuristic_info(cube)

    expected = max(
        info["sticker_lower_bound"],
        info["corner_lower_bound"],
        info["edge_lower_bound"],
        info["corner_pdb_bound"]
    )

    assert_equal(
        info["combined_lower_bound"],
        expected,
        "Combined heuristic is not MAX of components."
    )

    print(
        "✓ Test 7 - Combined MAX logic"
    )


# ============================================================
# TEST 8
# ============================================================

def test_compare_api():

    cube = Cube()

    cube.execute_sequence(
        "R U F"
    )

    result = compare_heuristics(cube)

    required = [
        "misplaced_stickers",
        "simple",
        "optimized",
        "corner_pdb",
        "stronger"
    ]

    for key in required:

        assert_true(
            key in result,
            f"Missing comparison field: {key}"
        )

    print(
        "✓ Test 8 - Comparison API"
    )


# ============================================================
# TEST 9
# ============================================================

def test_cube_unchanged():

    cube = Cube()

    cube.execute_sequence(
        "R U F L D B"
    )

    before = cube.get_state()

    stronger_heuristic(cube)

    after = cube.get_state()

    assert_equal(
        after,
        before,
        "Heuristic modified the cube."
    )

    print(
        "✓ Test 9 - Cube input unchanged"
    )


# ============================================================
# TEST 10
# ============================================================

def test_repeated_stability():

    cube = Cube()

    cube.execute_sequence(
        "R U F R' U' F'"
    )

    values = []

    for _ in range(5):

        values.append(
            stronger_heuristic(cube)
        )

    assert_true(
        len(set(values)) == 1,
        "Heuristic result is not stable."
    )

    print(
        "✓ Test 10 - Repeated stability"
    )


# ============================================================
# TEST 11
# ============================================================

def test_invalid_input():

    invalid_values = [
        None,
        123,
        "cube",
        [],
        {}
    ]

    for value in invalid_values:

        failed = False

        try:
            stronger_heuristic(value)

        except TypeError:
            failed = True

        assert_true(
            failed,
            "Invalid input was not rejected."
        )

    print(
        "✓ Test 11 - Invalid input protection"
    )


# ============================================================
# TEST 12
# ============================================================

def test_pdb_cache():

    cube = Cube()

    first = corner_permutation_heuristic(cube)
    second = corner_permutation_heuristic(cube)

    assert_equal(
        first,
        second,
        "PDB result changed between calls."
    )

    print(
        "✓ Test 12 - PDB cache stability"
    )


# ============================================================
# TEST 13
# ============================================================

def test_known_depth_lower_bound():

    tests = [
        ("R", 1),
        ("U", 1),
        ("F", 1),
        ("R U", 2),
        ("F R", 2),
        ("U L", 2),
        ("R U F", 3),
        ("L D B", 3)
    ]

    for scramble, known_depth in tests:

        cube = Cube()

        cube.execute_sequence(scramble)

        h = stronger_heuristic(cube)

        assert_true(
            h <= known_depth,
            (
                f"Heuristic is not admissible for "
                f"{scramble}: "
                f"h={h}, depth={known_depth}"
            )
        )

    print(
        "✓ Test 13 - Known-depth admissibility"
    )


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 70)
    print(
        "CUBEMIND AI - STAGE 06.17B"
    )
    print(
        "STRONGER DEEP-SOLVE HEURISTIC"
    )
    print("=" * 70)

    print()
    print(
        "Building the corner PDB may take a few seconds..."
    )
    print()

    test_solved_cube()
    test_one_move_states()
    test_two_move_states()
    test_double_moves()
    test_stronger_never_weaker()
    test_pdb_information()
    test_combined_is_maximum()
    test_compare_api()
    test_cube_unchanged()
    test_repeated_stability()
    test_invalid_input()
    test_pdb_cache()
    test_known_depth_lower_bound()

    print()
    print("=" * 70)
    print(
        "✓ ALL 13 STAGE 06.17B TESTS PASSED"
    )
    print(
        "STAGE 06.17B: VALID"
    )
    print("=" * 70)


if __name__ == "__main__":
    main()