# ============================================================
# CubeMind AI
# Stage 06.15-B - Stronger Heuristic IDA* Integration
# ============================================================

from simulator.cube import Cube

from solver.result import SolverResult

from solver.moves import VALID_MOVES

from solver.search import copy_cube

from solver.heuristic import stronger_heuristic


# ============================================================
# BASE SOLVER
# ============================================================

class Solver:

    def __init__(self, name="BaseSolver"):

        self.name = name

    def solve(self, cube):

        if not isinstance(cube, Cube):

            raise TypeError(
                "Expected Cube object."
            )

        if cube.is_solved():

            return SolverResult(
                solved=True,
                moves=[],
                nodes_expanded=0,
                algorithm=self.name
            )

        return SolverResult(
            solved=False,
            moves=[],
            nodes_expanded=0,
            algorithm=self.name
        )


# ============================================================
# BFS SOLVER
# ============================================================

class BFSSolver(Solver):

    def __init__(
        self,
        max_depth=6
    ):

        super().__init__(
            name="BFS"
        )

        if not isinstance(
            max_depth,
            int
        ):

            raise TypeError(
                "max_depth must be an integer."
            )

        if max_depth < 0:

            raise ValueError(
                "max_depth cannot be negative."
            )

        self.max_depth = max_depth

    def solve(self, cube):

        if not isinstance(cube, Cube):

            raise TypeError(
                "Expected Cube object."
            )

        if cube.is_solved():

            return SolverResult(
                solved=True,
                moves=[],
                nodes_expanded=0,
                algorithm=self.name
            )

        from collections import deque

        root_cube = copy_cube(cube)

        queue = deque()

        queue.append(
            (
                root_cube,
                []
            )
        )

        visited = set()

        visited.add(
            self._state_key(root_cube)
        )

        nodes_expanded = 0

        while queue:

            current_cube, path = queue.popleft()

            nodes_expanded += 1

            current_depth = len(path)

            if current_depth >= self.max_depth:
                continue

            for move in VALID_MOVES:

                next_cube = copy_cube(
                    current_cube
                )

                next_cube.move(
                    move
                )

                key = self._state_key(
                    next_cube
                )

                if key in visited:
                    continue

                visited.add(
                    key
                )

                next_path = (
                    path + [move]
                )

                if next_cube.is_solved():

                    return SolverResult(
                        solved=True,
                        moves=next_path,
                        nodes_expanded=nodes_expanded,
                        algorithm=self.name
                    )

                queue.append(
                    (
                        next_cube,
                        next_path
                    )
                )

        return SolverResult(
            solved=False,
            moves=[],
            nodes_expanded=nodes_expanded,
            algorithm=self.name
        )

    @staticmethod
    def _state_key(cube):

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
# IDA* SOLVER
# ============================================================

class IDAStarSolver(Solver):

    def __init__(
        self,
        max_depth=20
    ):

        super().__init__(
            name="IDA*"
        )

        if not isinstance(
            max_depth,
            int
        ):

            raise TypeError(
                "max_depth must be an integer."
            )

        if max_depth < 0:

            raise ValueError(
                "max_depth cannot be negative."
            )

        self.max_depth = max_depth

        self.nodes_expanded = 0

        self.solution = []

    # ========================================================
    # SOLVE
    # ========================================================

    def solve(self, cube):

        if not isinstance(cube, Cube):

            raise TypeError(
                "Expected Cube object."
            )

        # ----------------------------------------------------
        # Already solved
        # ----------------------------------------------------

        if cube.is_solved():

            return SolverResult(
                solved=True,
                moves=[],
                nodes_expanded=0,
                algorithm=self.name
            )

        # ----------------------------------------------------
        # Reset search information
        # ----------------------------------------------------

        self.nodes_expanded = 0

        self.solution = []

        start_cube = copy_cube(
            cube
        )

        # ----------------------------------------------------
        # STRONGER HEURISTIC
        #
        # Stage 06.15
        #
        # Uses:
        #   - sticker lower bound
        #   - corner lower bound
        #   - edge lower bound
        #
        # combined using MAX(...)
        #
        # This remains an admissible lower bound according
        # to the heuristic design validated in Stage 06.15.
        # ----------------------------------------------------

        threshold = stronger_heuristic(
            start_cube
        )

        # ----------------------------------------------------
        # Iterative Deepening
        # ----------------------------------------------------

        while threshold <= self.max_depth:

            path = []

            result = self._search(
                cube=start_cube,
                path=path,
                g=0,
                threshold=threshold,
                previous_move=None
            )

            # ------------------------------------------------
            # Solution found
            # ------------------------------------------------

            if result is True:

                return SolverResult(
                    solved=True,
                    moves=self.solution.copy(),
                    nodes_expanded=self.nodes_expanded,
                    algorithm=self.name
                )

            # ------------------------------------------------
            # No further solution possible
            # ------------------------------------------------

            if result == float("inf"):

                break

            # ------------------------------------------------
            # Increase threshold
            # ------------------------------------------------

            threshold = result

        return SolverResult(
            solved=False,
            moves=[],
            nodes_expanded=self.nodes_expanded,
            algorithm=self.name
        )

    # ========================================================
    # IDA* DEPTH-FIRST SEARCH
    # ========================================================

    def _search(
        self,
        cube,
        path,
        g,
        threshold,
        previous_move
    ):

        self.nodes_expanded += 1

        # ----------------------------------------------------
        # GOAL TEST FIRST
        # ----------------------------------------------------

        if cube.is_solved():

            self.solution = path.copy()

            return True

        # ----------------------------------------------------
        # STRONGER HEURISTIC
        # ----------------------------------------------------

        h = stronger_heuristic(
            cube
        )

        # ----------------------------------------------------
        # f(n) = g(n) + h(n)
        # ----------------------------------------------------

        f = g + h

        # ----------------------------------------------------
        # Threshold pruning
        # ----------------------------------------------------

        if f > threshold:

            return f

        # ----------------------------------------------------
        # Maximum depth
        # ----------------------------------------------------

        if g >= self.max_depth:

            return float("inf")

        minimum = float("inf")

        # ----------------------------------------------------
        # Generate moves
        # ----------------------------------------------------

        for move in VALID_MOVES:

            # ------------------------------------------------
            # Prevent three consecutive turns of the same
            # face.
            #
            # Example:
            #
            # R R R
            #
            # can always be represented more efficiently as
            # R'
            #
            # Immediate inverse moves are still allowed:
            #
            # R -> R'
            #
            # This is required to solve a one-move scramble.
            # ------------------------------------------------

            if previous_move is not None:

                if (
                    len(path) >= 2
                    and path[-2][0]
                    == previous_move[0]
                    and move[0]
                    == previous_move[0]
                ):

                    continue

            # ------------------------------------------------
            # Create child
            # ------------------------------------------------

            next_cube = copy_cube(
                cube
            )

            next_cube.move(
                move
            )

            path.append(
                move
            )

            result = self._search(
                cube=next_cube,
                path=path,
                g=g + 1,
                threshold=threshold,
                previous_move=move
            )

            path.pop()

            # ------------------------------------------------
            # Solution found
            # ------------------------------------------------

            if result is True:

                return True

            # ------------------------------------------------
            # Track smallest exceeded threshold
            # ------------------------------------------------

            if result < minimum:

                minimum = result

        return minimum


# ============================================================
# KOCIEMBA PLACEHOLDER
# ============================================================

class KociembaSolver(Solver):

    def __init__(self):

        super().__init__(
            name="Kociemba"
        )

    def solve(self, cube):

        if not isinstance(cube, Cube):

            raise TypeError(
                "Expected Cube object."
            )

        if cube.is_solved():

            return SolverResult(
                solved=True,
                moves=[],
                nodes_expanded=0,
                algorithm=self.name
            )

        return SolverResult(
            solved=False,
            moves=[],
            nodes_expanded=0,
            algorithm=self.name
        )