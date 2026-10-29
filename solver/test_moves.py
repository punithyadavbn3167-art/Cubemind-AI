# ============================================================
# CubeMind AI
# Stage 06.2 - Move Utilities Test
# ============================================================

import random

from simulator.cube import Cube

from solver.moves import (
    VALID_MOVES,
    is_valid_move,
    validate_move,
    inverse_move,
    parse_sequence,
    inverse_sequence,
    normalize_sequence
)


def test_valid_moves():

    assert len(VALID_MOVES) == 18

    for move in VALID_MOVES:
        assert is_valid_move(move)

    print("✓ Test 1 - 18 valid moves")


def test_invalid_moves():

    invalid_moves = [
        "",
        "X",
        "UU",
        "R3",
        "F''",
        "ABC"
    ]

    for move in invalid_moves:

        assert not is_valid_move(move)

        try:
            validate_move(move)
            assert False
        except ValueError:
            pass

    print("✓ Test 2 - Invalid moves rejected")


def test_move_inverses():

    expected = {
        "U": "U'",
        "U'": "U",
        "U2": "U2",

        "D": "D'",
        "D'": "D",
        "D2": "D2",

        "R": "R'",
        "R'": "R",
        "R2": "R2",

        "L": "L'",
        "L'": "L",
        "L2": "L2",

        "F": "F'",
        "F'": "F",
        "F2": "F2",

        "B": "B'",
        "B'": "B",
        "B2": "B2"
    }

    for move, expected_inverse in expected.items():
        assert inverse_move(move) == expected_inverse

    print("✓ Test 3 - Move inverses correct")


def test_sequence_parsing():

    sequence = "R U R' U'"

    moves = parse_sequence(sequence)

    assert moves == [
        "R",
        "U",
        "R'",
        "U'"
    ]

    assert parse_sequence("") == []

    print("✓ Test 4 - Sequence parsing")


def test_inverse_sequence():

    sequence = "R U F"

    inverse = inverse_sequence(sequence)

    assert inverse == [
        "F'",
        "U'",
        "R'"
    ]

    sequence = "R2 U F'"

    inverse = inverse_sequence(sequence)

    assert inverse == [
        "F",
        "U'",
        "R2"
    ]

    print("✓ Test 5 - Inverse sequences correct")


def test_normalization():

    sequence = "   R   U   F'   "

    normalized = normalize_sequence(sequence)

    assert normalized == "R U F'"

    print("✓ Test 6 - Sequence normalization")


def test_move_inverse_with_cube():

    for move in VALID_MOVES:

        cube = Cube()

        cube.move(move)
        cube.move(inverse_move(move))

        assert cube.is_solved()

    print(
        "✓ Test 7 - Every move + inverse returns solved"
    )


def test_sequence_inverse_with_cube():

    sequences = [
        "R U F",
        "U R2 F' L",
        "B D R U",
        "F F U R' D2",
        "L B2 U' F R"
    ]

    for sequence in sequences:

        cube = Cube()

        cube.execute_sequence(sequence)

        inverse = inverse_sequence(sequence)

        cube.execute_sequence(
            " ".join(inverse)
        )

        assert cube.is_solved()

    print(
        "✓ Test 8 - Sequence + inverse returns solved"
    )


def test_random_sequences():

    for _ in range(100):

        length = random.randint(1, 30)

        sequence = random.choices(
            VALID_MOVES,
            k=length
        )

        sequence_string = " ".join(sequence)

        cube = Cube()

        cube.execute_sequence(
            sequence_string
        )

        inverse = inverse_sequence(
            sequence_string
        )

        cube.execute_sequence(
            " ".join(inverse)
        )

        assert cube.is_solved()

    print(
        "✓ Test 9 - 100 random sequences passed"
    )


def test_empty_sequence():

    cube = Cube()

    cube.execute_sequence("")

    inverse = inverse_sequence("")

    assert inverse == []

    assert cube.is_solved()

    print("✓ Test 10 - Empty sequence handled")


def test_invalid_sequence():

    invalid_sequences = [
        "R X U",
        "U R3",
        "F UU",
        "ABC"
    ]

    for sequence in invalid_sequences:

        try:
            parse_sequence(sequence)
            assert False
        except ValueError:
            pass

    print(
        "✓ Test 11 - Invalid sequences rejected"
    )


if __name__ == "__main__":

    print("=" * 60)
    print("CUBEMIND AI - STAGE 06.2")
    print("MOVE UTILITIES TEST")
    print("=" * 60)

    test_valid_moves()
    test_invalid_moves()
    test_move_inverses()
    test_sequence_parsing()
    test_inverse_sequence()
    test_normalization()
    test_move_inverse_with_cube()
    test_sequence_inverse_with_cube()
    test_random_sequences()
    test_empty_sequence()
    test_invalid_sequence()

    print()
    print("=" * 60)
    print("✓ ALL MOVE UTILITY TESTS PASSED")
    print("STAGE 06.2: VALID")
    print("=" * 60)