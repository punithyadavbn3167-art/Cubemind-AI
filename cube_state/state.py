class CubeState:

    def __init__(
        self,
        front,
        right,
        back,
        left,
        up,
        down
    ):
        self.front = front
        self.right = right
        self.back = back
        self.left = left
        self.up = up
        self.down = down

    def all_stickers(self):
        return (
            self.front
            + self.right
            + self.back
            + self.left
            + self.up
            + self.down
        )

    def print_state(self):

        print("\n========== CUBE STATE ==========")

        print("FRONT :", self.front)
        print("RIGHT :", self.right)
        print("BACK  :", self.back)
        print("LEFT  :", self.left)
        print("UP    :", self.up)
        print("DOWN  :", self.down)

        print("\nTotal stickers:", len(self.all_stickers()))