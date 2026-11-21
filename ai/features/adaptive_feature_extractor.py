
from simulator.cube import Cube

from solver.heuristic_components import (
    CORNER_POSITIONS,
    EDGE_POSITIONS,
)


def count_misplaced_cubies(cube, positions):
    """
    Count cubies whose color signature does not match
    the solved signature at the same position.

    This detects incorrect cubie placement.
    It does not detect corner twists or edge flips.
    """

    current_state = cube.get_state()
    solved_state = Cube().get_state()

    misplaced = 0

    for position in positions:
        current_signature = frozenset(
            current_state[face][index]
            for face, index in position
        )

        solved_signature = frozenset(
            solved_state[face][index]
            for face, index in position
        )

        if current_signature != solved_signature:
            misplaced += 1

    return misplaced


def extract_adaptive_features(cube):
    """
    Extract inexpensive pre-search features.

    Does not build or access the Corner PDB.
    Does not modify the cube.
    """

    misplaced_corners = count_misplaced_cubies(
        cube,
        CORNER_POSITIONS
    )

    misplaced_edges = count_misplaced_cubies(
        cube,
        EDGE_POSITIONS
    )

    corner_lower_bound = (
        misplaced_corners + 3
    ) // 4

    edge_lower_bound = (
        misplaced_edges + 3
    ) // 4

    corner_edge_ratio = (
        misplaced_corners / misplaced_edges
        if misplaced_edges > 0
        else 0.0
    )

    return {
        "misplaced_corners": misplaced_corners,
        "misplaced_edges": misplaced_edges,
        "corner_lower_bound": corner_lower_bound,
        "edge_lower_bound": edge_lower_bound,
        "corner_edge_ratio": corner_edge_ratio,
    }
