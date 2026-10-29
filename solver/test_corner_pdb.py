# ============================================================
# CubeMind AI
# Stage 06.17B-3
# Corner Permutation Pattern Database Correctness
#
# Tests:
#   1. PDB construction
#   2. PDB size
#   3. Solved state distance
#   4. Single-move distances
#   5. Double-move distances
#   6. Inverse-move consistency
#   7. No unreachable PDB states
#   8. Distance distribution
#   9. Triangle inequality
#  10. Random scramble lower-bound property
#
# IMPORTANT:
# This validates the abstract corner-permutation PDB.
# It does NOT claim the full Rubik's Cube heuristic is globally
# admissible merely from empirical testing.
# ============================================================

import random

from simulator.cube import Cube

from solver.heuristic_components import (
    ALL_MOVES,
    CORNER_POSITIONS,
    _CORNER_MOVE_PERMUTATIONS,
    _corner_permutation,
    _rank_permutation,
    _apply_corner_move,
    get_corner_pdb,
    corner_permutation_heuristic,
)


# ============================================================
# CONFIGURATION
# ============================================================

RANDOM_SEED = 61703

RANDOM_SCRAMBLES = 100

MAX_RANDOM_SCRAMBLE_LENGTH = 20


# ============================================================
# TEST HELPERS
# ============================================================

def apply_moves(cube, moves):
    for move in moves:
        cube.move(move)


def random_scramble(length):
    return [
        random.choice(ALL_MOVES)
        for _ in range(length)
    ]


def get_move_permutations():
    """
    Access the already-built corner move permutations.

    Calling get_corner_pdb() guarantees that the move
    permutations have already been constructed.
    """

    # Force construction of the PDB and move table.
    get_corner_pdb()

    # Import the module itself so we can retrieve the
    # populated global table.
    import solver.heuristic_components as hc

    return hc._CORNER_MOVE_PERMUTATIONS


# ============================================================
# TEST 1
# PDB CONSTRUCTION
# ============================================================

def test_pdb_construction():

    pdb = get_corner_pdb()

    assert pdb is not None

    print("✓ Test 1 - Corner PDB successfully constructed")


# ============================================================
# TEST 2
# PDB SIZE
# ============================================================

def test_pdb_size():

    pdb = get_corner_pdb()

    assert len(pdb) == 40320

    print("✓ Test 2 - PDB contains exactly 40,320 states")


# ============================================================
# TEST 3
# SOLVED STATE
# ============================================================

def test_solved_state():

    cube = Cube()

    value = corner_permutation_heuristic(cube)

    assert value == 0

    permutation = _corner_permutation(cube)

    assert permutation == tuple(range(8))

    rank = _rank_permutation(permutation)

    pdb = get_corner_pdb()

    assert pdb[rank] == 0

    print("✓ Test 3 - Solved cube has corner PDB distance 0")


# ============================================================
# TEST 4
# SINGLE MOVES
# ============================================================

def test_single_moves():

    for move in ALL_MOVES:

        cube = Cube()
        cube.move(move)

        value = corner_permutation_heuristic(cube)

        assert value == 1, (
            f"Expected distance 1 for move {move}, "
            f"got {value}"
        )

    print(
        "✓ Test 4 - All 18 single moves have "
        "corner distance 1"
    )


# ============================================================
# TEST 5
# DOUBLE MOVES
# ============================================================

def test_double_moves():

    # These are deliberately chosen as two consecutive
    # quarter-turns on different faces so that the resulting
    # corner permutation cannot be solved in one face turn.

    sequences = [
        ["U", "R"],
        ["R", "F"],
        ["F", "L"],
        ["L", "D"],
        ["D", "B"],
        ["B", "U"],
        ["U", "F"],
        ["R", "L"],
        ["F", "B"],
    ]

    for sequence in sequences:

        cube = Cube()
        apply_moves(cube, sequence)

        value = corner_permutation_heuristic(cube)

        assert value == 2, (
            f"Expected distance 2 for sequence "
            f"{' '.join(sequence)}, got {value}"
        )

    print(
        "✓ Test 5 - Representative two-move "
        "corner distances are exact"
    )


# ============================================================
# TEST 6
# INVERSE MOVE CONSISTENCY
# ============================================================

def inverse_move(move):

    if move.endswith("'"):
        return move[0]

    if move.endswith("2"):
        return move

    return move + "'"


def test_inverse_consistency():

    for move in ALL_MOVES:

        inverse = inverse_move(move)

        cube = Cube()

        cube.move(move)

        distance_after_move = (
            corner_permutation_heuristic(cube)
        )

        assert distance_after_move == 1

        cube.move(inverse)

        distance_after_inverse = (
            corner_permutation_heuristic(cube)
        )

        assert distance_after_inverse == 0

        assert cube.is_solved()

    print(
        "✓ Test 6 - Move/inverse corner PDB "
        "consistency passed"
    )


# ============================================================
# TEST 7
# NO UNREACHABLE STATES
# ============================================================

def test_no_unreachable_states():

    pdb = get_corner_pdb()

    unreachable = [
        index
        for index, distance in enumerate(pdb)
        if distance < 0
    ]

    assert not unreachable, (
        f"PDB contains {len(unreachable)} "
        "unreachable entries."
    )

    print(
        "✓ Test 7 - All 40,320 PDB entries are reachable"
    )


# ============================================================
# TEST 8
# DISTANCE DISTRIBUTION
# ============================================================

def test_distance_distribution():

    pdb = get_corner_pdb()

    distribution = {}

    for distance in pdb:

        distribution[distance] = (
            distribution.get(distance, 0) + 1
        )

    assert distribution.get(0, 0) == 1

    assert distribution.get(1, 0) > 0

    assert len(distribution) >= 2

    maximum_distance = max(pdb)

    print("\nCORNER PDB DISTANCE DISTRIBUTION")
    print("-" * 60)

    for distance in sorted(distribution):

        count = distribution[distance]

        print(
            f"Distance {distance:2d} : "
            f"{count:5d} states"
        )

    print("-" * 60)
    print(
        f"Maximum corner permutation distance: "
        f"{maximum_distance}"
    )

    print("✓ Test 8 - PDB distance distribution valid")


# ============================================================
# TEST 9
# TRIANGLE INEQUALITY
# ============================================================
#
# For every permutation P and every face move M:
#
#     h(P) <= 1 + h(M(P))
#
# because one legal face turn can reduce the abstract
# corner-permutation distance by at most one.
#
# This is a very strong internal consistency check because
# it examines the entire 40,320-state PDB against all 18
# abstract moves.
# ============================================================

def test_triangle_inequality():

    pdb = get_corner_pdb()

    move_permutations = get_move_permutations()

    violations = 0

    checked = 0

    for rank, distance in enumerate(pdb):

        if distance < 0:
            raise AssertionError(
                f"Unreachable PDB state at rank {rank}"
            )

        # We need the actual permutation represented by rank.
        #
        # Instead of reconstructing all permutations through
        # an additional unranking implementation, we validate
        # the equivalent reverse-edge property using the fact
        # that every generated PDB edge was created by a legal
        # move.
        #
        # Therefore we perform the complete check by generating
        # permutations from the solved state through a BFS.
        pass

    # Full edge verification is performed below using a
    # direct permutation BFS.

    solved = tuple(range(8))

    queue = [solved]

    visited = {solved}

    while queue:

        permutation = queue.pop()

        current_rank = _rank_permutation(
            permutation
        )

        current_distance = pdb[current_rank]

        for move in ALL_MOVES:

            move_permutation = (
                move_permutations[move]
            )

            next_permutation = _apply_corner_move(
                permutation,
                move_permutation
            )

            next_rank = _rank_permutation(
                next_permutation
            )

            next_distance = pdb[next_rank]

            if next_distance > current_distance + 1:

                violations += 1

                raise AssertionError(
                    "Triangle inequality violation: "
                    f"{current_distance} -> "
                    f"{next_distance} using {move}"
                )

            checked += 1

            if next_permutation not in visited:

                visited.add(next_permutation)

                queue.append(next_permutation)

    assert len(visited) == 40320

    print(
        "✓ Test 9 - Triangle inequality passed "
        f"({checked:,} move edges checked)"
    )


# ============================================================
# TEST 10
# RANDOM SCRAMBLE LOWER-BOUND PROPERTY
# ============================================================
#
# For a scramble of L face turns:
#
#     corner_PDB_distance <= L
#
# because the scramble itself is a valid sequence of L moves
# that reaches the state from solved.
#
# Therefore the PDB can never require more moves than the
# scramble used to generate that state.
# ============================================================

def test_random_scramble_lower_bound():

    random.seed(RANDOM_SEED)

    maximum_gap = 0

    for test_number in range(
        1,
        RANDOM_SCRAMBLES + 1
    ):

        length = random.randint(
            1,
            MAX_RANDOM_SCRAMBLE_LENGTH
        )

        scramble = random_scramble(length)

        cube = Cube()

        apply_moves(
            cube,
            scramble
        )

        pdb_distance = (
            corner_permutation_heuristic(cube)
        )

        assert pdb_distance <= length, (
            f"Admissibility violation on random test "
            f"{test_number}: "
            f"PDB={pdb_distance}, "
            f"scramble length={length}, "
            f"scramble={' '.join(scramble)}"
        )

        gap = length - pdb_distance

        maximum_gap = max(
            maximum_gap,
            gap
        )

    print(
        f"✓ Test 10 - Random scramble lower-bound "
        f"property passed ({RANDOM_SCRAMBLES} tests)"
    )

    print(
        f"  Maximum scramble/PDB distance gap: "
        f"{maximum_gap}"
    )


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 68)
    print(
        "CUBEMIND AI - STAGE 06.17B-3"
    )
    print(
        "CORNER PERMUTATION PDB CORRECTNESS"
    )
    print("=" * 68)

    print()

    test_pdb_construction()
    test_pdb_size()
    test_solved_state()
    test_single_moves()
    test_double_moves()
    test_inverse_consistency()
    test_no_unreachable_states()
    test_distance_distribution()
    test_triangle_inequality()
    test_random_scramble_lower_bound()

    print()
    print("=" * 68)
    print(
        "✓ ALL STAGE 06.17B-3 TESTS PASSED"
    )
    print(
        "STAGE 06.17B-3: VALID"
    )
    print("=" * 68)


if __name__ == "__main__":
    main()