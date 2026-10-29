# ============================================================
# CubeMind AI
# Stage 06.3 - Search Node
# ============================================================


class SearchNode:

    def __init__(
        self,
        state,
        parent=None,
        move=None,
        depth=0
    ):

        self.state = state

        self.parent = parent

        self.move = move

        self.depth = depth

    # ========================================================
    # GET PATH
    # ========================================================

    def get_path(self):

        path = []

        current = self

        while current is not None:

            if current.move is not None:
                path.append(current.move)

            current = current.parent

        path.reverse()

        return path

    # ========================================================
    # PATH AS STRING
    # ========================================================

    def get_path_string(self):

        return " ".join(
            self.get_path()
        )

    # ========================================================
    # CHILD NODE
    # ========================================================

    def create_child(
        self,
        state,
        move
    ):

        return SearchNode(
            state=state,
            parent=self,
            move=move,
            depth=self.depth + 1
        )