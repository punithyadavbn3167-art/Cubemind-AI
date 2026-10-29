# ============================================================
# CubeMind AI
# Stage 06.1 - Solver Result
# ============================================================


class SolverResult:

    # ========================================================
    # INITIALIZE
    # ========================================================

    def __init__(
        self,
        solved,
        moves=None,
        nodes_expanded=0,
        algorithm="unknown"
    ):

        self.solved = solved

        self.moves = (
            moves
            if moves is not None
            else []
        )

        self.nodes_expanded = (
            nodes_expanded
        )

        self.algorithm = algorithm

    # ========================================================
    # MOVE COUNT
    # ========================================================

    @property
    def move_count(self):

        return len(self.moves)

    # ========================================================
    # SOLUTION STRING
    # ========================================================

    @property
    def solution(self):

        return " ".join(
            self.moves
        )

    # ========================================================
    # STRING REPRESENTATION
    # ========================================================

    def __str__(self):

        if self.solved:

            return (
                f"Solved using "
                f"{self.algorithm}: "
                f"{self.solution} "
                f"({self.move_count} moves)"
            )

        return (
            f"Not solved using "
            f"{self.algorithm}"
        )