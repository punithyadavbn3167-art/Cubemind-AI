# ============================================================
# CubeMind AI
# Stage 06.17B
# Stronger Deep-Solve Heuristic
#
# Components:
#   1. Misplaced stickers
#   2. Misplaced corners
#   3. Misplaced edges
#   4. Corner permutation pattern database
#
# The final heuristic is the MAXIMUM of admissible bounds.
# ============================================================

from collections import deque
from functools import lru_cache

from simulator.cube import Cube


# ============================================================
# CONSTANTS
# ============================================================

FACE_NAMES = [
    "front",
    "right",
    "back",
    "left",
    "up",
    "down"
]

ALL_MOVES = [
    "U", "U2", "U'",
    "D", "D2", "D'",
    "R", "R2", "R'",
    "L", "L2", "L'",
    "F", "F2", "F'",
    "B", "B2", "B'"
]


# ============================================================
# CORNER POSITION DEFINITIONS
# ============================================================

CORNER_POSITIONS = [
    (("front", 0), ("up", 6), ("left", 2)),
    (("front", 2), ("up", 8), ("right", 0)),
    (("front", 6), ("down", 0), ("left", 8)),
    (("front", 8), ("down", 2), ("right", 6)),
    (("back", 0), ("up", 2), ("right", 2)),
    (("back", 2), ("up", 0), ("left", 0)),
    (("back", 6), ("down", 8), ("right", 8)),
    (("back", 8), ("down", 6), ("left", 6))
]


# ============================================================
# EDGE POSITION DEFINITIONS
# ============================================================

EDGE_POSITIONS = [
    (("front", 1), ("up", 7)),
    (("front", 5), ("right", 3)),
    (("front", 7), ("down", 1)),
    (("front", 3), ("left", 5)),
    (("back", 1), ("up", 1)),
    (("back", 5), ("right", 5)),
    (("back", 7), ("down", 7)),
    (("back", 3), ("left", 3)),
    (("up", 5), ("right", 1)),
    (("up", 3), ("left", 1)),
    (("down", 5), ("right", 7)),
    (("down", 3), ("left", 7))
]


# ============================================================
# BASIC VALIDATION
# ============================================================

def validate_cube(cube):
    if not isinstance(cube, Cube):
        raise TypeError("Expected Cube object.")


# ============================================================
# STICKER HEURISTIC
# ============================================================

def count_misplaced_stickers(cube):
    validate_cube(cube)

    state = cube.get_state()
    count = 0

    for face in FACE_NAMES:
        stickers = state[face]
        center = stickers[4]

        for index, sticker in enumerate(stickers):

            # Center sticker is always correct relative
            # to its own face.
            if index == 4:
                continue

            if sticker != center:
                count += 1

    return count


# ============================================================
# SIGNATURE HELPERS
# ============================================================

def solved_corner_signatures(cube):
    validate_cube(cube)

    state = cube.get_state()
    signatures = []

    for position in CORNER_POSITIONS:

        colors = []

        for face, index in position:
            colors.append(state[face][index])

        signatures.append(frozenset(colors))

    return signatures


def current_corner_signatures(cube):
    validate_cube(cube)

    state = cube.get_state()
    signatures = []

    for position in CORNER_POSITIONS:

        colors = []

        for face, index in position:
            colors.append(state[face][index])

        signatures.append(frozenset(colors))

    return signatures


def solved_edge_signatures(cube):
    validate_cube(cube)

    state = cube.get_state()
    signatures = []

    for position in EDGE_POSITIONS:

        colors = []

        for face, index in position:
            colors.append(state[face][index])

        signatures.append(frozenset(colors))

    return signatures


def current_edge_signatures(cube):
    validate_cube(cube)

    state = cube.get_state()
    signatures = []

    for position in EDGE_POSITIONS:

        colors = []

        for face, index in position:
            colors.append(state[face][index])

        signatures.append(frozenset(colors))

    return signatures


# ============================================================
# MISPLACED CORNERS
# ============================================================

def count_misplaced_corners(cube):
    validate_cube(cube)

    solved = solved_corner_signatures(Cube())
    current = current_corner_signatures(cube)

    count = 0

    for signature in current:

        if signature not in solved:
            count += 1

    return count


# ============================================================
# MISPLACED EDGES
# ============================================================

def count_misplaced_edges(cube):
    validate_cube(cube)

    solved = solved_edge_signatures(Cube())
    current = current_edge_signatures(cube)

    count = 0

    for signature in current:

        if signature not in solved:
            count += 1

    return count


# ============================================================
# OLD ADMISSIBLE LOWER BOUNDS
# ============================================================

def corner_lower_bound(cube):

    misplaced = count_misplaced_corners(cube)

    # One face turn affects at most four corner cubies.
    return (misplaced + 3) // 4


def edge_lower_bound(cube):

    misplaced = count_misplaced_edges(cube)

    # One face turn affects at most four edge cubies.
    return (misplaced + 3) // 4


def sticker_lower_bound(cube):

    misplaced = count_misplaced_stickers(cube)

    # One face turn changes at most 20 stickers.
    return (misplaced + 19) // 20


# ============================================================
# CORNER PDB
# ============================================================
#
# We encode a corner permutation as:
#
#   (p0,p1,p2,p3,p4,p5,p6,p7)
#
# where each value identifies which solved corner cubie
# currently occupies that position.
#
# There are:
#
#   8! = 40,320
#
# possible permutations.
#
# BFS from the solved permutation gives the exact minimum
# number of face turns needed to restore corner permutation.
#
# This is admissible because every full cube move also
# produces exactly one abstract corner-permutation move.
# ============================================================


_CORNER_PDB = None
_CORNER_MOVE_PERMUTATIONS = None
_CORNER_SIGNATURE_TO_ID = None


def _corner_signature_from_state(state, position):

    colors = []

    for face, index in position:
        colors.append(state[face][index])

    return frozenset(colors)


def _build_corner_identity_table():

    solved_cube = Cube()
    state = solved_cube.get_state()

    signature_to_id = {}

    for corner_id, position in enumerate(CORNER_POSITIONS):

        signature = _corner_signature_from_state(
            state,
            position
        )

        signature_to_id[signature] = corner_id

    if len(signature_to_id) != 8:
        raise RuntimeError(
            "Failed to construct 8 unique solved corner signatures."
        )

    return signature_to_id


def _corner_permutation(cube):

    validate_cube(cube)

    global _CORNER_SIGNATURE_TO_ID

    if _CORNER_SIGNATURE_TO_ID is None:
        _CORNER_SIGNATURE_TO_ID = (
            _build_corner_identity_table()
        )

    state = cube.get_state()

    permutation = []

    for position in CORNER_POSITIONS:

        signature = _corner_signature_from_state(
            state,
            position
        )

        if signature not in _CORNER_SIGNATURE_TO_ID:
            raise ValueError(
                "Cube contains an unknown corner cubie."
            )

        corner_id = _CORNER_SIGNATURE_TO_ID[signature]

        permutation.append(corner_id)

    return tuple(permutation)


# ============================================================
# CORNER PERMUTATION RANKING
# ============================================================

def _rank_permutation(permutation):

    n = len(permutation)

    rank = 0

    for i in range(n):

        smaller = 0

        for j in range(i + 1, n):

            if permutation[j] < permutation[i]:
                smaller += 1

        rank += smaller * _factorial(n - i - 1)

    return rank


def _factorial(n):

    result = 1

    for value in range(2, n + 1):
        result *= value

    return result


# ============================================================
# CORNER MOVE PERMUTATIONS
# ============================================================

def _build_corner_move_permutations():

    solved = Cube()

    solved_ids = _corner_permutation(solved)

    if solved_ids != tuple(range(8)):
        raise RuntimeError(
            "Solved cube corner indexing is inconsistent."
        )

    move_permutations = {}

    for move in ALL_MOVES:

        cube = Cube()

        cube.move(move)

        permutation = _corner_permutation(cube)

        move_permutations[move] = permutation

    return move_permutations


def _apply_corner_move(permutation, move_permutation):

    # The generated move permutation tells us which solved
    # cubie appears at each position after the move.
    #
    # For an arbitrary permutation:
    #
    # new[position] = old[move_source_position]

    new_permutation = [None] * 8

    for position in range(8):

        source = move_permutation[position]

        new_permutation[position] = permutation[source]

    return tuple(new_permutation)


# ============================================================
# BUILD CORNER PDB
# ============================================================

def _build_corner_pdb():

    global _CORNER_MOVE_PERMUTATIONS

    if _CORNER_MOVE_PERMUTATIONS is None:

        _CORNER_MOVE_PERMUTATIONS = (
            _build_corner_move_permutations()
        )

    solved_permutation = tuple(range(8))

    solved_rank = _rank_permutation(
        solved_permutation
    )

    distances = [-1] * 40320

    distances[solved_rank] = 0

    queue = deque()

    queue.append(solved_permutation)

    while queue:

        permutation = queue.popleft()

        current_rank = _rank_permutation(
            permutation
        )

        current_distance = distances[current_rank]

        for move in ALL_MOVES:

            move_permutation = (
                _CORNER_MOVE_PERMUTATIONS[move]
            )

            next_permutation = _apply_corner_move(
                permutation,
                move_permutation
            )

            next_rank = _rank_permutation(
                next_permutation
            )

            if distances[next_rank] == -1:

                distances[next_rank] = (
                    current_distance + 1
                )

                queue.append(next_permutation)

    # Every one of the 8! permutations must be reachable.
    if any(distance < 0 for distance in distances):

        raise RuntimeError(
            "Corner permutation PDB is incomplete."
        )

    return tuple(distances)


# ============================================================
# LAZY PDB ACCESS
# ============================================================

def get_corner_pdb():

    global _CORNER_PDB

    if _CORNER_PDB is None:

        print(
            "\nBuilding corner permutation pattern "
            "database..."
        )

        _CORNER_PDB = _build_corner_pdb()

        print(
            "Corner PDB ready: "
            "40,320 states"
        )

    return _CORNER_PDB


# ============================================================
# CORNER PDB HEURISTIC
# ============================================================

def corner_permutation_heuristic(cube):

    validate_cube(cube)

    permutation = _corner_permutation(cube)

    rank = _rank_permutation(permutation)

    pdb = get_corner_pdb()

    return pdb[rank]


# ============================================================
# STRONGER COMBINED HEURISTIC
# ============================================================

def combined_lower_bound(cube):

    validate_cube(cube)

    sticker_bound = sticker_lower_bound(cube)

    corner_bound = corner_lower_bound(cube)

    edge_bound = edge_lower_bound(cube)

    corner_pdb_bound = (
        corner_permutation_heuristic(cube)
    )

    return max(
        sticker_bound,
        corner_bound,
        edge_bound,
        corner_pdb_bound
    )


# ============================================================
# FULL HEURISTIC REPORT
# ============================================================

def heuristic_components(cube):

    validate_cube(cube)

    misplaced_stickers = (
        count_misplaced_stickers(cube)
    )

    misplaced_corners = (
        count_misplaced_corners(cube)
    )

    misplaced_edges = (
        count_misplaced_edges(cube)
    )

    sticker_bound = sticker_lower_bound(cube)

    corner_bound = corner_lower_bound(cube)

    edge_bound = edge_lower_bound(cube)

    corner_pdb_bound = (
        corner_permutation_heuristic(cube)
    )

    combined_bound = max(
        sticker_bound,
        corner_bound,
        edge_bound,
        corner_pdb_bound
    )

    return {
        "misplaced_stickers": misplaced_stickers,
        "misplaced_corners": misplaced_corners,
        "misplaced_edges": misplaced_edges,

        "sticker_lower_bound": sticker_bound,
        "corner_lower_bound": corner_bound,
        "edge_lower_bound": edge_bound,

        "corner_pdb_bound": corner_pdb_bound,

        "combined_lower_bound": combined_bound
    }