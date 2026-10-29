# ============================================================
# CubeMind AI
# Stage 06.3 - Search Foundation
# ============================================================


from simulator.cube import Cube

from solver.moves import (
    VALID_MOVES,
    parse_sequence
)

from solver.node import SearchNode


# ============================================================
# STATE KEY
# ============================================================

def state_key(cube):

    if not isinstance(cube, Cube):

        raise TypeError(
            "Expected Cube object."
        )

    state = cube.get_state()

    key = []

    for face in [
        "front",
        "right",
        "back",
        "left",
        "up",
        "down"
    ]:

        key.extend(
            state[face]
        )

    return tuple(key)


# ============================================================
# STATE COPY
# ============================================================

def copy_cube(cube):

    if not isinstance(cube, Cube):

        raise TypeError(
            "Expected Cube object."
        )

    new_cube = Cube()

    new_cube.set_state(
        cube.get_state()
    )

    return new_cube


# ============================================================
# APPLY MOVE
# ============================================================

def apply_move(
    cube,
    move
):

    if not isinstance(cube, Cube):

        raise TypeError(
            "Expected Cube object."
        )

    new_cube = copy_cube(cube)

    new_cube.move(move)

    return new_cube


# ============================================================
# APPLY SEQUENCE
# ============================================================

def apply_sequence(
    cube,
    sequence
):

    if not isinstance(cube, Cube):

        raise TypeError(
            "Expected Cube object."
        )

    moves = parse_sequence(
        sequence
    )

    new_cube = copy_cube(cube)

    for move in moves:

        new_cube.move(move)

    return new_cube


# ============================================================
# VISITED STATE SET
# ============================================================

class VisitedStates:

    def __init__(self):

        self.states = set()

    def add(self, cube):

        key = state_key(cube)

        self.states.add(key)

    def contains(self, cube):

        key = state_key(cube)

        return key in self.states

    def size(self):

        return len(self.states)

    def clear(self):

        self.states.clear()


# ============================================================
# SEARCH FRONTIER
# ============================================================

class SearchFrontier:

    def __init__(self):

        self.nodes = []

    def add(self, node):

        if not isinstance(
            node,
            SearchNode
        ):

            raise TypeError(
                "Expected SearchNode."
            )

        self.nodes.append(node)

    def remove(self):

        if not self.nodes:

            return None

        return self.nodes.pop(0)

    def is_empty(self):

        return len(self.nodes) == 0

    def size(self):

        return len(self.nodes)


# ============================================================
# GENERATE CHILDREN
# ============================================================

def generate_children(
    node,
    allowed_moves=None
):

    if not isinstance(
        node,
        SearchNode
    ):

        raise TypeError(
            "Expected SearchNode."
        )

    if allowed_moves is None:

        allowed_moves = VALID_MOVES

    children = []

    for move in allowed_moves:

        child_cube = apply_move(
            node.state,
            move
        )

        child = node.create_child(
            state=child_cube,
            move=move
        )

        children.append(child)

    return children