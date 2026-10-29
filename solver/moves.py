# ============================================================
# CubeMind AI
# Stage 06.2 - Move Utilities
# ============================================================


# ============================================================
# VALID MOVES
# ============================================================

VALID_MOVES = [
    "U", "U'", "U2",
    "D", "D'", "D2",
    "R", "R'", "R2",
    "L", "L'", "L2",
    "F", "F'", "F2",
    "B", "B'", "B2"
]


FACE_MOVES = [
    "U",
    "D",
    "R",
    "L",
    "F",
    "B"
]


# ============================================================
# MOVE VALIDATION
# ============================================================

def is_valid_move(move):

    return move in VALID_MOVES


def validate_move(move):

    if not is_valid_move(move):

        raise ValueError(
            f"Invalid move: {move}"
        )

    return True


# ============================================================
# MOVE INVERSE
# ============================================================

def inverse_move(move):

    validate_move(move)

    # Example:
    # R' -> R
    if move.endswith("'"):

        return move[0]

    # Example:
    # R2 -> R2
    if move.endswith("2"):

        return move

    # Example:
    # R -> R'
    return move + "'"


# ============================================================
# SEQUENCE PARSING
# ============================================================

def parse_sequence(sequence):

    if not isinstance(sequence, str):

        raise TypeError(
            "Move sequence must be a string."
        )

    sequence = sequence.strip()

    if not sequence:

        return []

    moves = sequence.split()

    for move in moves:

        validate_move(move)

    return moves


# ============================================================
# INVERSE SEQUENCE
# ============================================================

def inverse_sequence(sequence):

    moves = parse_sequence(sequence)

    # Reverse the order first
    reversed_moves = moves[::-1]

    # Then invert every move
    return [
        inverse_move(move)
        for move in reversed_moves
    ]


# ============================================================
# NORMALIZE SEQUENCE
# ============================================================

def normalize_sequence(sequence):

    moves = parse_sequence(sequence)

    return " ".join(moves)