# ============================================================
# CubeMind AI
# Stage 06.17B
# Stronger Deep-Solve Heuristic API
# ============================================================


from simulator.cube import Cube

from solver.heuristic_components import (
    count_misplaced_stickers,
    count_misplaced_corners,
    count_misplaced_edges,

    sticker_lower_bound,
    corner_lower_bound,
    edge_lower_bound,

    corner_permutation_heuristic,

    combined_lower_bound,
    heuristic_components
)


# ============================================================
# VALIDATION
# ============================================================

def validate_cube(cube):

    if not isinstance(cube, Cube):
        raise TypeError(
            "Expected Cube object."
        )


# ============================================================
# BASIC HEURISTICS
# ============================================================

def misplaced_stickers(cube):

    validate_cube(cube)

    return count_misplaced_stickers(cube)


def simple_heuristic(cube):

    validate_cube(cube)

    misplaced = misplaced_stickers(cube)

    if misplaced == 0:
        return 0

    return 1


def optimized_heuristic(cube):

    validate_cube(cube)

    return sticker_lower_bound(cube)


# ============================================================
# NEW STAGE 06.17B HEURISTIC
# ============================================================

def stronger_heuristic(cube):

    validate_cube(cube)

    return combined_lower_bound(cube)


# ============================================================
# MAIN HEURISTIC
# ============================================================

def heuristic(cube):

    validate_cube(cube)

    return stronger_heuristic(cube)


# ============================================================
# BACKWARD-COMPATIBLE API
# ============================================================

def misplaced_stickers_heuristic(cube):

    validate_cube(cube)

    return stronger_heuristic(cube)


# ============================================================
# GOAL TEST
# ============================================================

def is_goal(cube):

    validate_cube(cube)

    return cube.is_solved()


# ============================================================
# INFORMATION API
# ============================================================

def heuristic_info(cube):

    validate_cube(cube)

    info = heuristic_components(cube)

    # --------------------------------------------------------
    # Backward compatibility
    # --------------------------------------------------------
    # Older Stage 06.5 tests expect the dictionary to contain
    # a key named "heuristic".
    #
    # The current main heuristic is the combined lower bound,
    # so expose that value through the old API name as well.
    # --------------------------------------------------------

    info["heuristic"] = info["combined_lower_bound"]

    return info


# ============================================================
# HEURISTIC COMPARISON
# ============================================================

def compare_heuristics(cube):

    validate_cube(cube)

    return {
        "misplaced_stickers":
            misplaced_stickers(cube),

        "simple":
            simple_heuristic(cube),

        "optimized":
            optimized_heuristic(cube),

        "corner_pdb":
            corner_permutation_heuristic(cube),

        "stronger":
            stronger_heuristic(cube)
    }