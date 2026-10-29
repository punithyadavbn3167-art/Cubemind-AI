# ============================================================
# CubeMind AI
# Stage 06.15 - Stronger Heuristic Tests
# ============================================================


from simulator.cube import Cube


from solver.heuristic import (
    misplaced_stickers,
    simple_heuristic,
    optimized_heuristic,
    stronger_heuristic,
    heuristic,
    heuristic_info,
    compare_heuristics
)


from solver.heuristic_components import (
    count_misplaced_corners,
    count_misplaced_edges,

    sticker_lower_bound,
    corner_lower_bound,
    edge_lower_bound,

    corner_permutation_heuristic,

    combined_lower_bound
)


# ============================================================
# TEST 1
# SOLVED CUBE
# ============================================================

def test_solved_cube():

    cube = Cube()

    assert misplaced_stickers(
        cube
    ) == 0

    assert count_misplaced_corners(
        cube
    ) == 0

    assert count_misplaced_edges(
        cube
    ) == 0

    assert sticker_lower_bound(
        cube
    ) == 0

    assert corner_lower_bound(
        cube
    ) == 0

    assert edge_lower_bound(
        cube
    ) == 0

    assert combined_lower_bound(
        cube
    ) == 0

    assert stronger_heuristic(
        cube
    ) == 0

    print(
        "✓ Test 1 - Solved cube"
    )


# ============================================================
# TEST 2
# ONE MOVE
# ============================================================

def test_one_move():

    cube = Cube()

    cube.move("R")

    h = stronger_heuristic(
        cube
    )

    assert h >= 1

    assert h <= 1

    print(
        "✓ Test 2 - One-move scramble"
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

    h = stronger_heuristic(
        cube
    )

    assert h >= 1

    assert h <= 2

    print(
        "✓ Test 3 - Two-move scramble"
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

    h = stronger_heuristic(
        cube
    )

    assert h >= 1

    assert h <= 3

    print(
        "✓ Test 4 - Three-move scramble"
    )


# ============================================================
# TEST 5
# PRIME MOVE
# ============================================================

def test_prime_move():

    cube = Cube()

    cube.move("R'")

    h = stronger_heuristic(
        cube
    )

    assert h >= 1

    assert h <= 1

    print(
        "✓ Test 5 - Prime move"
    )


# ============================================================
# TEST 6
# DOUBLE MOVE
# ============================================================

def test_double_move():

    cube = Cube()

    cube.move("R2")

    h = stronger_heuristic(
        cube
    )

    assert h >= 1

    assert h <= 2

    print(
        "✓ Test 6 - Double move"
    )


# ============================================================
# TEST 7
# ALL SIX FACES
# ============================================================

def test_all_faces():

    moves = [
        "F",
        "R",
        "B",
        "L",
        "U",
        "D"
    ]

    for move in moves:

        cube = Cube()

        cube.move(
            move
        )

        h = stronger_heuristic(
            cube
        )

        assert h >= 1

    print(
        "✓ Test 7 - All six faces"
    )


# ============================================================
# TEST 8
# HEURISTIC COMPONENTS
# ============================================================

def test_components():

    cube = Cube()

    cube.execute_sequence(
        "R U F"
    )

    info = heuristic_info(
        cube
    )

    required_keys = [
        "misplaced_stickers",
        "misplaced_corners",
        "misplaced_edges",

        "sticker_lower_bound",
        "corner_lower_bound",
        "edge_lower_bound",

        "corner_pdb_bound",

        "combined_lower_bound"
    ]

    for key in required_keys:

        assert key in info

    print(
        "✓ Test 8 - Heuristic component report"
    )


# ============================================================
# TEST 9
# LOWER-BOUND CONSISTENCY
# ============================================================

def test_lower_bound_consistency():

    scrambles = [
        "R",
        "U",
        "F",
        "R U",
        "F R",
        "R U F",
        "L D B",
        "R U F L"
    ]

    for scramble in scrambles:

        cube = Cube()

        cube.execute_sequence(
            scramble
        )

        sticker = (
            sticker_lower_bound(
                cube
            )
        )

        corner = (
            corner_lower_bound(
                cube
            )
        )

        edge = (
            edge_lower_bound(
                cube
            )
        )

        corner_pdb = (
            corner_permutation_heuristic(
                cube
            )
        )

        combined = (
            combined_lower_bound(
                cube
            )
        )

        assert sticker >= 0

        assert corner >= 0

        assert edge >= 0

        assert corner_pdb >= 0

        assert combined == max(
            sticker,
            corner,
            edge,
            corner_pdb
        )

    print(
        "✓ Test 9 - Lower-bound consistency"
    )


# ============================================================
# TEST 10
# STRONGER HEURISTIC NEVER BELOW OLD
# ============================================================

def test_stronger_not_weaker():

    scrambles = [
        "R",
        "U",
        "F",
        "R U",
        "F R",
        "R U F",
        "L D B",
        "R U F L"
    ]

    for scramble in scrambles:

        cube = Cube()

        cube.execute_sequence(
            scramble
        )

        old_h = optimized_heuristic(
            cube
        )

        new_h = stronger_heuristic(
            cube
        )

        assert new_h >= old_h

    print(
        "✓ Test 10 - Stronger heuristic is never weaker"
    )


# ============================================================
# TEST 11
# MAIN HEURISTIC USES STRONGER VERSION
# ============================================================

def test_main_heuristic():

    cube = Cube()

    cube.execute_sequence(
        "R U F"
    )

    assert heuristic(
        cube
    ) == stronger_heuristic(
        cube
    )

    print(
        "✓ Test 11 - Main heuristic uses Stage 06.15 heuristic"
    )


# ============================================================
# TEST 12
# COMPARISON API
# ============================================================

def test_comparison_api():

    cube = Cube()

    cube.execute_sequence(
        "R U"
    )

    result = compare_heuristics(
        cube
    )

    assert (
        "misplaced_stickers"
        in result
    )

    assert (
        "simple"
        in result
    )

    assert (
        "optimized"
        in result
    )

    assert (
        "corner_pdb"
        in result
    )

    assert (
        "stronger"
        in result
    )

    assert (
        result["stronger"]
        >=
        result["optimized"]
    )

    print(
        "✓ Test 12 - Heuristic comparison API"
    )


# ============================================================
# TEST 13
# INPUT PROTECTION
# ============================================================

def test_input_protection():

    invalid_inputs = [
        None,
        123,
        "cube",
        [],
        {}
    ]

    for invalid in invalid_inputs:

        try:

            stronger_heuristic(
                invalid
            )

        except TypeError:

            pass

        else:

            raise AssertionError(
                "Invalid input was accepted."
            )

    print(
        "✓ Test 13 - Input protection"
    )


# ============================================================
# TEST 14
# REPEATED HEURISTIC EVALUATION
# ============================================================

def test_repeated_evaluation():

    cube = Cube()

    cube.execute_sequence(
        "R U F R'"
    )

    values = []

    for _ in range(10):

        values.append(
            stronger_heuristic(
                cube
            )
        )

    assert all(
        value == values[0]
        for value in values
    )

    print(
        "✓ Test 14 - Repeated heuristic stability"
    )


# ============================================================
# TEST 15
# CUBE STATE UNCHANGED
# ============================================================

def test_cube_unchanged():

    cube = Cube()

    cube.execute_sequence(
        "R U F"
    )

    before = cube.get_state()

    stronger_heuristic(
        cube
    )

    after = cube.get_state()

    assert before == after

    print(
        "✓ Test 15 - Heuristic does not modify cube"
    )


# ============================================================
# TEST 16
# HEURISTIC INFORMATION CONSISTENCY
# ============================================================

def test_information_consistency():

    cube = Cube()

    cube.execute_sequence(
        "R U F"
    )

    info = heuristic_info(
        cube
    )

    assert (
        info["misplaced_stickers"]
        ==
        misplaced_stickers(cube)
    )

    assert (
        info["sticker_lower_bound"]
        ==
        sticker_lower_bound(cube)
    )

    assert (
        info["corner_lower_bound"]
        ==
        corner_lower_bound(cube)
    )

    assert (
        info["edge_lower_bound"]
        ==
        edge_lower_bound(cube)
    )

    assert (
        info["corner_pdb_bound"]
        ==
        corner_permutation_heuristic(cube)
    )

    assert (
        info["combined_lower_bound"]
        ==
        stronger_heuristic(cube)
    )

    assert (
        info["heuristic"]
        ==
        stronger_heuristic(cube)
    )

    print(
        "✓ Test 16 - Heuristic information consistency"
    )


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 60)

    print(
        "CUBEMIND AI - STAGE 06.15"
    )

    print(
        "STRONGER CUBE HEURISTIC"
    )

    print("=" * 60)

    print()

    test_solved_cube()

    test_one_move()

    test_two_moves()

    test_three_moves()

    test_prime_move()

    test_double_move()

    test_all_faces()

    test_components()

    test_lower_bound_consistency()

    test_stronger_not_weaker()

    test_main_heuristic()

    test_comparison_api()

    test_input_protection()

    test_repeated_evaluation()

    test_cube_unchanged()

    test_information_consistency()

    print()

    print("=" * 60)

    print(
        "✓ ALL 16 STAGE 06.15 TESTS PASSED"
    )

    print(
        "STAGE 06.15: VALID"
    )

    print("=" * 60)


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":

    main()