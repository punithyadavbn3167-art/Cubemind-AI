# ============================================================
# CubeMind AI
# Stage 06.17B-1
# Simulator Cubie Consistency Diagnostic
# ============================================================

from simulator.cube import Cube


# ============================================================
# STANDARD CORNER POSITIONS
# ============================================================

CORNER_POSITIONS = [
    (("front", 0), ("up", 6), ("left", 2)),
    (("front", 2), ("up", 8), ("right", 0)),
    (("front", 6), ("down", 0), ("left", 8)),
    (("front", 8), ("down", 2), ("right", 6)),

    (("back", 0), ("up", 2), ("right", 2)),
    (("back", 2), ("up", 0), ("left", 0)),
    (("back", 6), ("down", 8), ("right", 8)),
    (("back", 8), ("down", 6), ("left", 6)),
]


MOVES = [
    "U", "U2", "U'",
    "D", "D2", "D'",
    "R", "R2", "R'",
    "L", "L2", "L'",
    "F", "F2", "F'",
    "B", "B2", "B'"
]


# ============================================================
# SIGNATURE
# ============================================================

def get_corner_signatures(cube):

    state = cube.get_state()

    signatures = []

    for position in CORNER_POSITIONS:

        colors = []

        for face, index in position:
            colors.append(
                state[face][index]
            )

        signatures.append(
            frozenset(colors)
        )

    return signatures


# ============================================================
# SOLVED CORNER SIGNATURES
# ============================================================

def get_solved_signatures():

    cube = Cube()

    return get_corner_signatures(cube)


# ============================================================
# CHECK SINGLE MOVE
# ============================================================

def test_single_moves():

    solved = get_solved_signatures()

    for move in MOVES:

        cube = Cube()

        cube.move(move)

        current = get_corner_signatures(cube)

        unknown = [
            signature
            for signature in current
            if signature not in solved
        ]

        if unknown:

            print()
            print("FAILED MOVE:", move)

            print(
                "Unknown corner signatures:"
            )

            for signature in unknown:
                print(
                    "  ",
                    sorted(signature)
                )

            return False

    print(
        "✓ All 18 single moves preserve "
        "corner signatures"
    )

    return True


# ============================================================
# CHECK RANDOM SEQUENCES
# ============================================================

def test_sequences():

    tests = [
        "R U",
        "R U F",
        "R U F L",
        "D B R U",
        "R U F R'",
        "L D B L'",
        "R U R' U'",
        "F R U R' U' F'",
        "R U F L D B",
        "B L' R F2 U D'"
    ]

    solved = get_solved_signatures()

    for sequence in tests:

        cube = Cube()

        cube.execute_sequence(
            sequence
        )

        current = get_corner_signatures(
            cube
        )

        unknown = [
            signature
            for signature in current
            if signature not in solved
        ]

        if unknown:

            print()
            print(
                "FAILED SEQUENCE:",
                sequence
            )

            print(
                "Unknown corner signatures:"
            )

            for signature in unknown:
                print(
                    "  ",
                    sorted(signature)
                )

            return False

    print(
        "✓ All multi-move sequences preserve "
        "corner signatures"
    )

    return True


# ============================================================
# CHECK CORNER COUNT
# ============================================================

def test_corner_count():

    cube = Cube()

    signatures = get_corner_signatures(
        cube
    )

    if len(signatures) != 8:

        print(
            "✗ Expected 8 corners."
        )

        return False

    print(
        "✓ Exactly 8 corner positions detected"
    )

    return True


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 70)
    print(
        "CUBEMIND AI - STAGE 06.17B-1"
    )
    print(
        "SIMULATOR CORNER CONSISTENCY DIAGNOSTIC"
    )
    print("=" * 70)

    print()

    results = []

    results.append(
        test_corner_count()
    )

    results.append(
        test_single_moves()
    )

    results.append(
        test_sequences()
    )

    print()
    print("=" * 70)

    if all(results):

        print(
            "✓ SIMULATOR CORNER CONSISTENCY: VALID"
        )

        print(
            "STAGE 06.17B-1: VALID"
        )

    else:

        print(
            "✗ SIMULATOR CORNER CONSISTENCY: FAILED"
        )

        print(
            "STAGE 06.17B-1: NOT VALID"
        )

    print("=" * 70)


if __name__ == "__main__":
    main()