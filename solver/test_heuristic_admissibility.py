# ============================================================
# CubeMind AI
# Stage 06.16 - Heuristic Correctness & Admissibility Stress Test
# ============================================================

from simulator.cube import Cube

from solver.heuristic import (
    stronger_heuristic,
    heuristic_info
)

from solver.solver import IDAStarSolver

from solver.verifier import verify_solution


# ============================================================
# CONFIGURATION
# ============================================================

MAX_DEPTH = 6

# Deterministic scrambles.
# We deliberately keep these relatively shallow because the
# purpose of this stage is heuristic correctness, not large
# search benchmarking.
TEST_SCRAMBLES = [

    # --------------------------------------------------------
    # Depth 1
    # --------------------------------------------------------

    "R",
    "U",
    "F",
    "L",
    "D",
    "B",

    "R'",
    "U'",
    "F'",
    "L'",
    "D'",
    "B'",

    "R2",
    "U2",
    "F2",
    "L2",
    "D2",
    "B2",

    # --------------------------------------------------------
    # Depth 2
    # --------------------------------------------------------

    "R U",
    "R F",
    "R L",
    "U F",
    "U B",
    "F D",
    "L B",
    "D R",

    # --------------------------------------------------------
    # Depth 3
    # --------------------------------------------------------

    "R U F",
    "R F U",
    "U L B",
    "D B R",
    "F L D",
    "B R U",

    "R U R'",
    "F R U'",
    "L D F'",
    "B U R'",

    # --------------------------------------------------------
    # Depth 4
    # --------------------------------------------------------

    "R U F L",
    "D B R U",
    "F L D B",
    "R F U R'",
    "L D B L'",
    "U R F U'",

    # --------------------------------------------------------
    # Repeated-face patterns
    # --------------------------------------------------------

    "R R",
    "U U",
    "F F",

    "R R R",
    "U U U",
    "F F F",

    # --------------------------------------------------------
    # Mixed patterns
    # --------------------------------------------------------

    "R U R' U'",
    "F R F' R'",
    "U F U' F'",
    "L D L' D'",
]


# ============================================================
# UTILITY
# ============================================================

def create_scrambled_cube(scramble):

    cube = Cube()

    cube.execute_sequence(
        scramble
    )

    return cube


# ============================================================
# TEST 1
# SOLVED CUBE HEURISTIC
# ============================================================

def test_solved_cube():

    cube = Cube()

    h = stronger_heuristic(
        cube
    )

    assert h == 0, (
        f"Solved cube heuristic must be 0, got {h}"
    )

    print(
        "✓ Test 1 - Solved cube heuristic = 0"
    )


# ============================================================
# TEST 2
# HEURISTIC NEVER NEGATIVE
# ============================================================

def test_non_negative():

    for scramble in TEST_SCRAMBLES:

        cube = create_scrambled_cube(
            scramble
        )

        h = stronger_heuristic(
            cube
        )

        assert h >= 0, (
            f"Negative heuristic for {scramble}: {h}"
        )

    print(
        "✓ Test 2 - Heuristic never negative"
    )


# ============================================================
# TEST 3
# HEURISTIC DOES NOT EXCEED MAX TEST DEPTH
# ============================================================

def test_depth_upper_bound():

    for scramble in TEST_SCRAMBLES:

        cube = create_scrambled_cube(
            scramble
        )

        h = stronger_heuristic(
            cube
        )

        assert h <= MAX_DEPTH, (
            f"Heuristic {h} exceeds test depth "
            f"{MAX_DEPTH} for {scramble}"
        )

    print(
        "✓ Test 3 - Heuristic within known test depth"
    )


# ============================================================
# TEST 4
# ONE-MOVE STATES
# ============================================================

def test_one_move_states():

    moves = [
        "R",
        "U",
        "F",
        "L",
        "D",
        "B",
        "R'",
        "U'",
        "F'",
        "L'",
        "D'",
        "B'",
        "R2",
        "U2",
        "F2",
        "L2",
        "D2",
        "B2"
    ]

    for move in moves:

        cube = create_scrambled_cube(
            move
        )

        h = stronger_heuristic(
            cube
        )

        assert h <= 1, (
            f"Heuristic overestimated one-move "
            f"state {move}: h={h}"
        )

    print(
        "✓ Test 4 - All one-move states admissible"
    )


# ============================================================
# TEST 5
# SOLVER-VERIFIED DISTANCE
# ============================================================

def test_solver_verified_distance():

    for scramble in TEST_SCRAMBLES:

        cube = create_scrambled_cube(
            scramble
        )

        solver = IDAStarSolver(
            max_depth=MAX_DEPTH
        )

        result = solver.solve(
            cube
        )

        assert result.solved, (
            f"Solver failed for {scramble}"
        )

        assert verify_solution(
            cube,
            result.moves
        ), (
            f"Invalid solution for {scramble}"
        )

        actual_distance = len(
            result.moves
        )

        h = stronger_heuristic(
            cube
        )

        assert h <= actual_distance, (
            f"Heuristic overestimate:\n"
            f"Scramble: {scramble}\n"
            f"Heuristic: {h}\n"
            f"Verified solution depth: "
            f"{actual_distance}"
        )

    print(
        "✓ Test 5 - Heuristic ≤ verified solution depth"
    )


# ============================================================
# TEST 6
# RANDOMIZED DETERMINISTIC SCRAMBLES
# ============================================================

def test_generated_scrambles():

    scramble_lengths = [
        1,
        2,
        3,
        4,
        5,
        6
    ]

    for length in scramble_lengths:

        for _ in range(3):

            cube = Cube()

            scramble = cube.generate_scramble(
                length
            )

            cube.execute_sequence(
                scramble
            )

            h = stronger_heuristic(
                cube
            )

            assert 0 <= h <= length, (
                f"Invalid heuristic:\n"
                f"Scramble: {scramble}\n"
                f"Length: {length}\n"
                f"Heuristic: {h}"
            )

            solver = IDAStarSolver(
                max_depth=length
            )

            result = solver.solve(
                cube
            )

            assert result.solved, (
                f"Generated scramble failed:\n"
                f"{scramble}"
            )

            assert verify_solution(
                cube,
                result.moves
            ), (
                f"Generated scramble solution "
                f"failed verification:\n{scramble}"
            )

            actual_distance = len(
                result.moves
            )

            assert h <= actual_distance, (
                f"Heuristic overestimate:\n"
                f"Scramble: {scramble}\n"
                f"Heuristic: {h}\n"
                f"Distance: {actual_distance}"
            )

    print(
        "✓ Test 6 - Generated scrambles admissible"
    )


# ============================================================
# TEST 7
# HEURISTIC COMPONENT CONSISTENCY
# ============================================================

def test_component_consistency():

    for scramble in TEST_SCRAMBLES:

        cube = create_scrambled_cube(
            scramble
        )

        info = heuristic_info(
            cube
        )

        assert (
            info["combined_lower_bound"]
            == stronger_heuristic(cube)
        )

        assert (
            info["misplaced_stickers"]
            >= 0
        )

        assert (
            info["misplaced_corners"]
            >= 0
        )

        assert (
            info["misplaced_edges"]
            >= 0
        )

        assert (
            info["sticker_lower_bound"]
            >= 0
        )

        assert (
            info["corner_lower_bound"]
            >= 0
        )

        assert (
            info["edge_lower_bound"]
            >= 0
        )

    print(
        "✓ Test 7 - Heuristic components consistent"
    )


# ============================================================
# TEST 8
# STRONGER HEURISTIC NEVER WEAKER THAN OPTIMIZED
# ============================================================

def test_stronger_not_weaker():

    from solver.heuristic import (
        optimized_heuristic
    )

    for scramble in TEST_SCRAMBLES:

        cube = create_scrambled_cube(
            scramble
        )

        old_h = optimized_heuristic(
            cube
        )

        new_h = stronger_heuristic(
            cube
        )

        assert new_h >= old_h, (
            f"Stronger heuristic became weaker:\n"
            f"Scramble: {scramble}\n"
            f"Old: {old_h}\n"
            f"New: {new_h}"
        )

    print(
        "✓ Test 8 - Stronger heuristic never weaker"
    )


# ============================================================
# TEST 9
# HEURISTIC DOES NOT MODIFY CUBE
# ============================================================

def test_no_cube_mutation():

    for scramble in TEST_SCRAMBLES:

        cube = create_scrambled_cube(
            scramble
        )

        before = cube.get_state()

        stronger_heuristic(
            cube
        )

        after = cube.get_state()

        assert before == after, (
            f"Cube modified by heuristic: {scramble}"
        )

    print(
        "✓ Test 9 - Heuristic does not modify cube"
    )


# ============================================================
# TEST 10
# REPEATED STABILITY
# ============================================================

def test_repeated_stability():

    for scramble in TEST_SCRAMBLES:

        cube = create_scrambled_cube(
            scramble
        )

        values = []

        for _ in range(5):

            values.append(
                stronger_heuristic(
                    cube
                )
            )

        assert len(
            set(values)
        ) == 1, (
            f"Heuristic unstable for {scramble}: "
            f"{values}"
        )

    print(
        "✓ Test 10 - Repeated heuristic stability"
    )


# ============================================================
# TEST 11
# MOVE-TO-SOLVED CONSISTENCY
# ============================================================

def test_move_solution_consistency():

    for move in [
        "R",
        "U",
        "F",
        "L",
        "D",
        "B",
        "R'",
        "U'",
        "F'",
        "L'",
        "D'",
        "B'"
    ]:

        cube = create_scrambled_cube(
            move
        )

        solver = IDAStarSolver(
            max_depth=1
        )

        result = solver.solve(
            cube
        )

        assert result.solved

        assert len(
            result.moves
        ) == 1

        assert verify_solution(
            cube,
            result.moves
        )

        h = stronger_heuristic(
            cube
        )

        assert h <= 1

    print(
        "✓ Test 11 - One-move solver consistency"
    )


# ============================================================
# TEST 12
# INVALID INPUT PROTECTION
# ============================================================

def test_input_protection():

    invalid_inputs = [
        None,
        123,
        "cube",
        [],
        {}
    ]

    for value in invalid_inputs:

        try:

            stronger_heuristic(
                value
            )

        except TypeError:

            pass

        else:

            raise AssertionError(
                f"Invalid input accepted: {value}"
            )

    print(
        "✓ Test 12 - Input protection"
    )


# ============================================================
# TEST 13
# MAX DEPTH VALIDATION
# ============================================================

def test_max_depth_validation():

    try:

        IDAStarSolver(
            max_depth=-1
        )

    except ValueError:

        pass

    else:

        raise AssertionError(
            "Negative max_depth accepted"
        )

    try:

        IDAStarSolver(
            max_depth="10"
        )

    except TypeError:

        pass

    else:

        raise AssertionError(
            "Non-integer max_depth accepted"
        )

    print(
        "✓ Test 13 - Solver max_depth validation"
    )


# ============================================================
# TEST 14
# FULL ADMISSIBILITY SUMMARY
# ============================================================

def test_final_admissibility_summary():

    checked = 0

    for scramble in TEST_SCRAMBLES:

        cube = create_scrambled_cube(
            scramble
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

        h = stronger_heuristic(
            cube
        )

        distance = len(
            result.moves
        )

        assert h <= distance

        checked += 1

    print(
        f"✓ Test 14 - Final admissibility check "
        f"({checked} states)"
    )


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 68)

    print(
        "CUBEMIND AI - STAGE 06.16"
    )

    print(
        "HEURISTIC CORRECTNESS & ADMISSIBILITY STRESS TEST"
    )

    print("=" * 68)

    print()

    test_solved_cube()

    test_non_negative()

    test_depth_upper_bound()

    test_one_move_states()

    test_solver_verified_distance()

    test_generated_scrambles()

    test_component_consistency()

    test_stronger_not_weaker()

    test_no_cube_mutation()

    test_repeated_stability()

    test_move_solution_consistency()

    test_input_protection()

    test_max_depth_validation()

    test_final_admissibility_summary()

    print()

    print("=" * 68)

    print(
        "✓ ALL 14 STAGE 06.16 TESTS PASSED"
    )

    print(
        "STAGE 06.16: VALID"
    )

    print("=" * 68)


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":

    main()