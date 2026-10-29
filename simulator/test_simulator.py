# ============================================================
# CubeMind AI - 3x3 Cube Simulator Test
# Stage 05.10 - Random Scramble Stress Testing
# ============================================================


from simulator.cube import Cube


# ============================================================
# CREATE INVERSE SEQUENCE
# ============================================================

def create_inverse_sequence(moves):

    inverse_moves = []

    for move in reversed(moves):

        if move.endswith("'"):

            inverse_moves.append(
                move[0]
            )

        elif move.endswith("2"):

            inverse_moves.append(
                move
            )

        else:

            inverse_moves.append(
                move + "'"
            )

    return " ".join(
        inverse_moves
    )


# ============================================================
# TEST MOVE + INVERSE
# ============================================================

def check_move(cube, move):

    print()
    print(f"Testing {move}...")

    cube.reset()

    original = cube.get_state()

    cube.move(move)

    if cube.is_solved():

        print(
            f"✗ {move} did not change cube"
        )

        return False

    if move.endswith("'"):

        inverse = move[0]

    elif move.endswith("2"):

        inverse = move

    else:

        inverse = move + "'"

    cube.move(inverse)

    restored = cube.get_state()

    if restored == original:

        print(
            f"✓ {move} + {inverse} "
            f"= original state"
        )

        return True

    print(
        f"✗ {move} + {inverse} "
        f"did NOT restore state"
    )

    return False


# ============================================================
# TEST FOUR QUARTER TURNS
# ============================================================

def check_four_moves(cube, move):

    print()
    print(f"Testing {move} × 4...")

    cube.reset()

    original = cube.get_state()

    for _ in range(4):

        cube.move(move)

    if cube.get_state() == original:

        print(
            f"✓ {move} × 4 "
            f"= original state"
        )

        return True

    print(
        f"✗ {move} × 4 "
        f"did NOT restore state"
    )

    return False


# ============================================================
# TEST DOUBLE MOVES
# ============================================================

def check_double_move(cube, move):

    print()
    print(f"Testing {move}...")

    cube.reset()

    original = cube.get_state()

    cube.move(move)

    if cube.is_solved():

        print(
            f"✗ {move} did not change cube"
        )

        return False

    cube.move(move)

    restored = cube.get_state()

    if restored == original:

        print(
            f"✓ {move} × {move} "
            f"= original state"
        )

        return True

    print(
        f"✗ {move} × {move} "
        f"did NOT restore state"
    )

    return False


# ============================================================
# TEST MOVE SEQUENCE
# ============================================================

def check_sequence(cube, sequence):

    print()
    print(
        f"Testing sequence: "
        f"{sequence}"
    )

    cube.reset()

    original = cube.get_state()

    executed_moves = cube.execute_sequence(
        sequence
    )

    expected_moves = sequence.split()

    if executed_moves != expected_moves:

        print(
            "✗ Parser returned wrong moves"
        )

        return False

    if cube.is_solved():

        print(
            "✗ Sequence did not change cube"
        )

        return False

    print(
        f"✓ Sequence executed: "
        f"{executed_moves}"
    )

    inverse_sequence = create_inverse_sequence(
        executed_moves
    )

    print(
        f"Inverse sequence: "
        f"{inverse_sequence}"
    )

    cube.execute_sequence(
        inverse_sequence
    )

    restored = cube.get_state()

    if restored == original:

        print(
            "✓ Sequence + inverse "
            "= original state"
        )

        return True

    print(
        "✗ Sequence + inverse "
        "did NOT restore state"
    )

    return False


# ============================================================
# TEST INVALID MOVE
# ============================================================

def check_invalid_move(cube):

    print()
    print(
        "Testing invalid move..."
    )

    cube.reset()

    try:

        cube.execute_sequence(
            "R U X"
        )

        print(
            "✗ Invalid move was accepted"
        )

        return False

    except ValueError:

        print(
            "✓ Invalid move correctly rejected"
        )

        return True


# ============================================================
# TEST EMPTY SEQUENCE
# ============================================================

def check_empty_sequence(cube):

    print()
    print(
        "Testing empty sequence..."
    )

    cube.reset()

    original = cube.get_state()

    result = cube.execute_sequence(
        ""
    )

    if result != []:

        print(
            "✗ Empty sequence did not "
            "return empty list"
        )

        return False

    if cube.get_state() != original:

        print(
            "✗ Empty sequence changed cube"
        )

        return False

    print(
        "✓ Empty sequence handled correctly"
    )

    return True


# ============================================================
# TEST WHITESPACE
# ============================================================

def check_whitespace_sequence(cube):

    print()
    print(
        "Testing whitespace sequence..."
    )

    cube.reset()

    original = cube.get_state()

    result = cube.execute_sequence(
        "   R   U   R'   U'   "
    )

    expected = [
        "R",
        "U",
        "R'",
        "U'"
    ]

    if result != expected:

        print(
            "✗ Whitespace parsing failed"
        )

        return False

    inverse = create_inverse_sequence(
        result
    )

    cube.execute_sequence(
        inverse
    )

    if cube.get_state() != original:

        print(
            "✗ Whitespace sequence "
            "did not restore"
        )

        return False

    print(
        "✓ Whitespace handled correctly"
    )

    return True


# ============================================================
# TEST SCRAMBLE FORMAT
# ============================================================

def check_scramble_format(
    cube,
    length=20
):

    print()
    print(
        f"Testing scramble generation "
        f"({length} moves)..."
    )

    scramble = cube.generate_scramble(
        length
    )

    print(
        f"Generated: {scramble}"
    )

    moves = scramble.split()

    # Check length
    if len(moves) != length:

        print(
            f"✗ Expected {length} moves, "
            f"got {len(moves)}"
        )

        return False

    valid_faces = {
        "U",
        "D",
        "R",
        "L",
        "F",
        "B"
    }

    valid_suffixes = {
        "",
        "'",
        "2"
    }

    for move in moves:

        if len(move) == 1:

            face = move
            suffix = ""

        elif len(move) == 2:

            face = move[0]
            suffix = move[1]

        else:

            print(
                f"✗ Invalid move format: "
                f"{move}"
            )

            return False

        if face not in valid_faces:

            print(
                f"✗ Invalid face: {move}"
            )

            return False

        if suffix not in valid_suffixes:

            print(
                f"✗ Invalid suffix: {move}"
            )

            return False

    for i in range(1, len(moves)):

        previous_face = moves[i - 1][0]
        current_face = moves[i][0]

        if previous_face == current_face:

            print(
                "✗ Consecutive same-face "
                f"moves detected: "
                f"{moves[i - 1]} "
                f"{moves[i]}"
            )

            return False

    print(
        "✓ Scramble format is valid"
    )

    print(
        "✓ Correct number of moves"
    )

    print(
        "✓ All moves are legal"
    )

    print(
        "✓ No consecutive same-face moves"
    )

    return True


# ============================================================
# TEST SCRAMBLE CHANGES CUBE
# ============================================================

def check_scramble_changes_cube(
    cube,
    length=20
):

    print()
    print(
        "Testing scramble changes cube..."
    )

    cube.reset()

    original = cube.get_state()

    scramble = cube.scramble(
        length
    )

    print(
        f"Scramble: {scramble}"
    )

    if cube.is_solved():

        print(
            "✗ Scramble did not "
            "change cube"
        )

        return False

    if cube.get_state() == original:

        print(
            "✗ Cube state remained "
            "unchanged"
        )

        return False

    print(
        "✓ Scramble changed cube"
    )

    return True


# ============================================================
# TEST SCRAMBLE + INVERSE
# ============================================================

def check_scramble_inverse(
    cube,
    length=20
):

    print()
    print(
        "Testing scramble + inverse..."
    )

    cube.reset()

    original = cube.get_state()

    scramble = cube.generate_scramble(
        length
    )

    moves = scramble.split()

    print(
        f"Scramble: {scramble}"
    )

    cube.execute_sequence(
        scramble
    )

    if cube.is_solved():

        print(
            "✗ Scramble did not "
            "change cube"
        )

        return False

    inverse = create_inverse_sequence(
        moves
    )

    print(
        f"Inverse: {inverse}"
    )

    cube.execute_sequence(
        inverse
    )

    if cube.get_state() == original:

        print(
            "✓ Scramble + inverse "
            "= original state"
        )

        return True

    print(
        "✗ Scramble + inverse "
        "did NOT restore state"
    )

    return False


# ============================================================
# STRESS TEST
# ============================================================

def stress_test_scrambles(
    cube,
    count=1000,
    length=20
):

    print()
    print("=" * 60)
    print(
        f"STRESS TEST: "
        f"{count} RANDOM SCRAMBLES"
    )
    print("=" * 60)

    for i in range(1, count + 1):

        # Reset cube
        cube.reset()

        # Save solved state
        original = cube.get_state()

        # Generate scramble
        scramble = cube.generate_scramble(
            length
        )

        moves = scramble.split()

        # ----------------------------------------------------
        # Check scramble length
        # ----------------------------------------------------

        if len(moves) != length:

            print()
            print(
                f"✗ FAILED at scramble "
                f"{i}"
            )

            print(
                "Reason: wrong scramble length"
            )

            print(
                f"Expected: {length}"
            )

            print(
                f"Received: {len(moves)}"
            )

            return False

        # ----------------------------------------------------
        # Check consecutive same-face moves
        # ----------------------------------------------------

        for j in range(
            1,
            len(moves)
        ):

            previous_face = moves[j - 1][0]
            current_face = moves[j][0]

            if previous_face == current_face:

                print()
                print(
                    f"✗ FAILED at scramble "
                    f"{i}"
                )

                print(
                    "Reason: consecutive "
                    "same-face moves"
                )

                print(
                    f"Scramble: {scramble}"
                )

                return False

        # ----------------------------------------------------
        # Apply scramble
        # ----------------------------------------------------

        cube.execute_sequence(
            scramble
        )

        # ----------------------------------------------------
        # Scramble should change cube
        # ----------------------------------------------------

        if cube.get_state() == original:

            print()
            print(
                f"✗ FAILED at scramble "
                f"{i}"
            )

            print(
                "Reason: scramble did not "
                "change cube"
            )

            print(
                f"Scramble: {scramble}"
            )

            return False

        # ----------------------------------------------------
        # Create inverse
        # ----------------------------------------------------

        inverse = create_inverse_sequence(
            moves
        )

        # ----------------------------------------------------
        # Apply inverse
        # ----------------------------------------------------

        cube.execute_sequence(
            inverse
        )

        # ----------------------------------------------------
        # Verify exact restoration
        # ----------------------------------------------------

        if cube.get_state() != original:

            print()
            print(
                f"✗ FAILED at scramble "
                f"{i}"
            )

            print(
                "Reason: inverse did not "
                "restore cube"
            )

            print(
                f"Scramble: {scramble}"
            )

            print(
                f"Inverse: {inverse}"
            )

            return False

        # ----------------------------------------------------
        # Progress
        # ----------------------------------------------------

        if (
            i <= 10
            or i % 100 == 0
            or i == count
        ):

            print(
                f"✓ Scramble "
                f"{i}/{count}"
            )

    print()
    print(
        f"✓ {count} random scrambles passed"
    )

    return True


# ============================================================
# STRESS TEST DIFFERENT LENGTHS
# ============================================================

def stress_test_lengths(cube):

    print()
    print("=" * 60)
    print(
        "STRESS TEST: DIFFERENT SCRAMBLE LENGTHS"
    )
    print("=" * 60)

    lengths = [
        1,
        5,
        10,
        20,
        30,
        50,
        100
    ]

    for length in lengths:

        cube.reset()

        original = cube.get_state()

        scramble = cube.generate_scramble(
            length
        )

        moves = scramble.split()

        if len(moves) != length:

            print(
                f"✗ Length {length} failed"
            )

            return False

        cube.execute_sequence(
            scramble
        )

        inverse = create_inverse_sequence(
            moves
        )

        cube.execute_sequence(
            inverse
        )

        if cube.get_state() != original:

            print(
                f"✗ Length {length} "
                "inverse failed"
            )

            return False

        print(
            f"✓ Length {length} passed"
        )

    return True


# ============================================================
# TEST INVALID SCRAMBLE LENGTH
# ============================================================

def check_invalid_scramble_length(
    cube
):

    print()
    print(
        "Testing invalid scramble lengths..."
    )

    invalid_lengths = [
        0,
        -1
    ]

    for length in invalid_lengths:

        try:

            cube.generate_scramble(
                length
            )

            print(
                f"✗ Accepted invalid "
                f"length: {length}"
            )

            return False

        except ValueError:

            print(
                f"✓ Rejected length: "
                f"{length}"
            )

    return True


# ============================================================
# TEST INVALID SCRAMBLE TYPE
# ============================================================

def check_invalid_scramble_type(
    cube
):

    print()
    print(
        "Testing invalid scramble type..."
    )

    try:

        cube.generate_scramble(
            "20"
        )

        print(
            "✗ Accepted string length"
        )

        return False

    except TypeError:

        print(
            "✓ Invalid type correctly rejected"
        )

        return True


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 60)
    print("CubeMind AI - Simulator Test")
    print("Stage 05.10 - Random Scramble Stress Testing")
    print("=" * 60)

    cube = Cube()

    all_passed = True

    # ========================================================
    # TEST 1 - INITIAL STATE
    # ========================================================

    print()

    if cube.is_solved():

        print(
            "✓ Initial cube is solved"
        )

    else:

        print(
            "✗ Initial cube is NOT solved"
        )

        all_passed = False

    # ========================================================
    # TEST 2 - BASIC MOVES
    # ========================================================

    moves = [
        "U",
        "D",
        "R",
        "L",
        "F",
        "B"
    ]

    for move in moves:

        if not check_move(
            cube,
            move
        ):

            all_passed = False

    # ========================================================
    # TEST 3 - PRIME MOVES
    # ========================================================

    prime_moves = [
        "U'",
        "D'",
        "R'",
        "L'",
        "F'",
        "B'"
    ]

    for move in prime_moves:

        if not check_move(
            cube,
            move
        ):

            all_passed = False

    # ========================================================
    # TEST 4 - FOUR MOVES
    # ========================================================

    for move in moves:

        if not check_four_moves(
            cube,
            move
        ):

            all_passed = False

    # ========================================================
    # TEST 5 - DOUBLE MOVES
    # ========================================================

    double_moves = [
        "U2",
        "D2",
        "R2",
        "L2",
        "F2",
        "B2"
    ]

    for move in double_moves:

        if not check_double_move(
            cube,
            move
        ):

            all_passed = False

    # ========================================================
    # TEST 6 - MOVE SEQUENCES
    # ========================================================

    sequences = [

        "R U R' U'",

        "R2 U2 F2",

        "R U R' U' F R2",

        "F R U R' U' F'",

        "R2 F2 U2 B2 L2 D2"

    ]

    for sequence in sequences:

        if not check_sequence(
            cube,
            sequence
        ):

            all_passed = False

    # ========================================================
    # TEST 7 - INVALID MOVE
    # ========================================================

    if not check_invalid_move(
        cube
    ):

        all_passed = False

    # ========================================================
    # TEST 8 - EMPTY SEQUENCE
    # ========================================================

    if not check_empty_sequence(
        cube
    ):

        all_passed = False

    # ========================================================
    # TEST 9 - WHITESPACE
    # ========================================================

    if not check_whitespace_sequence(
        cube
    ):

        all_passed = False

    # ========================================================
    # TEST 10 - SCRAMBLE FORMAT
    # ========================================================

    if not check_scramble_format(
        cube,
        20
    ):

        all_passed = False

    # ========================================================
    # TEST 11 - SCRAMBLE CHANGES CUBE
    # ========================================================

    if not check_scramble_changes_cube(
        cube,
        20
    ):

        all_passed = False

    # ========================================================
    # TEST 12 - SCRAMBLE + INVERSE
    # ========================================================

    if not check_scramble_inverse(
        cube,
        20
    ):

        all_passed = False

    # ========================================================
    # TEST 13 - DIFFERENT LENGTHS
    # ========================================================

    if not stress_test_lengths(
        cube
    ):

        all_passed = False

    # ========================================================
    # TEST 14 - 1000 RANDOM SCRAMBLES
    # ========================================================

    if not stress_test_scrambles(
        cube,
        count=1000,
        length=20
    ):

        all_passed = False

    # ========================================================
    # TEST 15 - INVALID LENGTH
    # ========================================================

    if not check_invalid_scramble_length(
        cube
    ):

        all_passed = False

    # ========================================================
    # TEST 16 - INVALID TYPE
    # ========================================================

    if not check_invalid_scramble_type(
        cube
    ):

        all_passed = False

    # ========================================================
    # FINAL RESULT
    # ========================================================

    print()
    print("=" * 60)
    print("SIMULATOR TEST RESULT")
    print("=" * 60)

    if all_passed:

        print()
        print(
            "✓ ALL SIMULATOR TESTS PASSED"
        )

        print()
        print(
            "✓ Basic moves working"
        )

        print(
            "✓ Prime moves working"
        )

        print(
            "✓ Double moves working"
        )

        print(
            "✓ Four-turn restoration working"
        )

        print(
            "✓ Move sequence parser working"
        )

        print(
            "✓ Sequence inverse working"
        )

        print(
            "✓ Invalid moves rejected"
        )

        print(
            "✓ Empty sequences handled"
        )

        print(
            "✓ Whitespace handled"
        )

        print(
            "✓ Random scramble generation working"
        )

        print(
            "✓ Scramble format validated"
        )

        print(
            "✓ Scramble changes cube"
        )

        print(
            "✓ Scramble inverse working"
        )

        print(
            "✓ Different scramble lengths passed"
        )

        print(
            "✓ 1000 random scrambles passed"
        )

        print(
            "✓ Invalid scramble lengths rejected"
        )

        print(
            "✓ Invalid scramble types rejected"
        )

        print()
        print(
            "STAGE 05.10: VALID"
        )

    else:

        print()
        print(
            "✗ SIMULATOR TEST FAILED"
        )


# ============================================================
# RUN
# ============================================================

if __name__ == "__main__":
    main()