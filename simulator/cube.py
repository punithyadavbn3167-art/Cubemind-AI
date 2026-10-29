# ============================================================
# CubeMind AI
# Stage 05.13 - Physically Correct Cube Move Mapping
# ============================================================

import random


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

VALID_FACE_MOVES = [
    "U",
    "D",
    "R",
    "L",
    "F",
    "B"
]


# ============================================================
# FACE GEOMETRY
#
# Coordinate system:
#
# X = right
# Y = down
# Z = front
#
# Every face has:
#   normal = outward direction
#   right  = direction of increasing column
#   down   = direction of increasing row
# ============================================================

FACE_GEOMETRY = {

    "front": {
        "normal": (0, 0, 1),
        "right":  (1, 0, 0),
        "down":   (0, 1, 0)
    },

    "right": {
        "normal": (1, 0, 0),
        "right":  (0, 0, -1),
        "down":   (0, 1, 0)
    },

    "back": {
        "normal": (0, 0, -1),
        "right":  (-1, 0, 0),
        "down":   (0, 1, 0)
    },

    "left": {
        "normal": (-1, 0, 0),
        "right":  (0, 0, 1),
        "down":   (0, 1, 0)
    },

    "up": {
        "normal": (0, -1, 0),
        "right":  (1, 0, 0),
        "down":   (0, 0, 1)
    },

    "down": {
        "normal": (0, 1, 0),
        "right":  (1, 0, 0),
        "down":   (0, 0, -1)
    }
}


# ============================================================
# VECTOR UTILITIES
# ============================================================

def vector_scale(vector, value):

    return (
        vector[0] * value,
        vector[1] * value,
        vector[2] * value
    )


def vector_dot(a, b):

    return (
        a[0] * b[0]
        + a[1] * b[1]
        + a[2] * b[2]
    )


def vector_cross(a, b):

    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0]
    )


def vector_add(a, b):

    return (
        a[0] + b[0],
        a[1] + b[1],
        a[2] + b[2]
    )


# ============================================================
# VECTOR ROTATION
# ============================================================

def rotate_vector_90(vector, axis):

    cross = vector_cross(
        axis,
        vector
    )

    dot = vector_dot(
        axis,
        vector
    )

    return (
        cross[0] + axis[0] * dot,
        cross[1] + axis[1] * dot,
        cross[2] + axis[2] * dot
    )


def rotate_vector_minus_90(vector, axis):

    result = vector

    for _ in range(3):

        result = rotate_vector_90(
            result,
            axis
        )

    return result


# ============================================================
# CUBE CLASS
# ============================================================

class Cube:

    def __init__(self):

        self.reset()

    # ========================================================
    # RESET
    # ========================================================

    def reset(self):

        self.faces = {

            "front": ["F"] * 9,

            "right": ["R"] * 9,

            "back": ["B"] * 9,

            "left": ["L"] * 9,

            "up": ["U"] * 9,

            "down": ["D"] * 9
        }

    # ========================================================
    # GET STATE
    # ========================================================

    def get_state(self):

        return {
            face: self.faces[face].copy()
            for face in FACE_NAMES
        }

    # ========================================================
    # SET STATE
    # ========================================================

    def set_state(self, state):

        if not isinstance(state, dict):

            raise TypeError(
                "Cube state must be a dictionary."
            )

        for face in FACE_NAMES:

            if face not in state:

                raise ValueError(
                    f"Missing face in cube state: {face}"
                )

            if len(state[face]) != 9:

                raise ValueError(
                    f"{face} must contain exactly 9 stickers."
                )

        self.faces = {
            face: state[face].copy()
            for face in FACE_NAMES
        }

    # ========================================================
    # ROTATE FACE CLOCKWISE
    # ========================================================

    def rotate_face_clockwise(self, face):

        if face not in FACE_NAMES:

            raise ValueError(
                f"Invalid face: {face}"
            )

        old = self.faces[face]

        self.faces[face] = [

            old[6], old[3], old[0],

            old[7], old[4], old[1],

            old[8], old[5], old[2]
        ]

    # ========================================================
    # ROTATE FACE COUNTER-CLOCKWISE
    # ========================================================

    def rotate_face_counter_clockwise(self, face):

        if face not in FACE_NAMES:

            raise ValueError(
                f"Invalid face: {face}"
            )

        old = self.faces[face]

        self.faces[face] = [

            old[2], old[5], old[8],

            old[1], old[4], old[7],

            old[0], old[3], old[6]
        ]

    # ========================================================
    # STICKER -> 3D GEOMETRY
    # ========================================================

    def _sticker_to_geometry(self, face, index):

        geometry = FACE_GEOMETRY[face]

        normal = geometry["normal"]
        right = geometry["right"]
        down = geometry["down"]

        row = index // 3
        col = index % 3

        horizontal = col - 1
        vertical = row - 1

        position = vector_add(

            normal,

            vector_add(

                vector_scale(
                    right,
                    horizontal
                ),

                vector_scale(
                    down,
                    vertical
                )
            )
        )

        return position, normal

    # ========================================================
    # 3D GEOMETRY -> STICKER
    # ========================================================

    def _geometry_to_sticker(self, position, normal):

        target_face = None

        for face in FACE_NAMES:

            if FACE_GEOMETRY[face]["normal"] == normal:

                target_face = face
                break

        if target_face is None:

            raise RuntimeError(
                f"Invalid sticker normal: {normal}"
            )

        geometry = FACE_GEOMETRY[target_face]

        right = geometry["right"]
        down = geometry["down"]

        relative = (

            position[0] - normal[0],

            position[1] - normal[1],

            position[2] - normal[2]
        )

        col_offset = vector_dot(
            relative,
            right
        )

        row_offset = vector_dot(
            relative,
            down
        )

        col = int(col_offset + 1)
        row = int(row_offset + 1)

        if not (0 <= row <= 2):

            raise RuntimeError(
                f"Invalid sticker row: {row}"
            )

        if not (0 <= col <= 2):

            raise RuntimeError(
                f"Invalid sticker column: {col}"
            )

        index = row * 3 + col

        return target_face, index

    # ========================================================
    # PHYSICAL LAYER ROTATION
    # ========================================================

    def _rotate_layer(self, face, clockwise=True):

        if face not in FACE_NAMES:

            raise ValueError(
                f"Invalid face: {face}"
            )

        axis = FACE_GEOMETRY[face]["normal"]

        old_faces = {
            name: self.faces[name].copy()
            for name in FACE_NAMES
        }

        new_faces = {
            name: old_faces[name].copy()
            for name in FACE_NAMES
        }

        # ----------------------------------------------------
        # Move every sticker physically belonging to layer.
        # ----------------------------------------------------

        for source_face in FACE_NAMES:

            for index in range(9):

                sticker = old_faces[
                    source_face
                ][index]

                position, normal = (
                    self._sticker_to_geometry(
                        source_face,
                        index
                    )
                )

                # Only stickers belonging to the selected
                # outer layer are rotated.

                if vector_dot(position, axis) != 1:

                    continue

                if clockwise:

                    new_position = rotate_vector_90(
                        position,
                        axis
                    )

                    new_normal = rotate_vector_90(
                        normal,
                        axis
                    )

                else:

                    new_position = rotate_vector_minus_90(
                        position,
                        axis
                    )

                    new_normal = rotate_vector_minus_90(
                        normal,
                        axis
                    )

                target_face, target_index = (
                    self._geometry_to_sticker(
                        new_position,
                        new_normal
                    )
                )

                new_faces[
                    target_face
                ][target_index] = sticker

        self.faces = new_faces

    # ========================================================
    # U MOVES
    # ========================================================

    def move_U(self):

        self._rotate_layer(
            "up",
            clockwise=True
        )

    def move_U_prime(self):

        self._rotate_layer(
            "up",
            clockwise=False
        )

    def move_U_twice(self):

        self._rotate_layer(
            "up",
            clockwise=True
        )

        self._rotate_layer(
            "up",
            clockwise=True
        )

    # ========================================================
    # D MOVES
    # ========================================================

    def move_D(self):

        self._rotate_layer(
            "down",
            clockwise=True
        )

    def move_D_prime(self):

        self._rotate_layer(
            "down",
            clockwise=False
        )

    def move_D_twice(self):

        self._rotate_layer(
            "down",
            clockwise=True
        )

        self._rotate_layer(
            "down",
            clockwise=True
        )

    # ========================================================
    # R MOVES
    # ========================================================

    def move_R(self):

        self._rotate_layer(
            "right",
            clockwise=True
        )

    def move_R_prime(self):

        self._rotate_layer(
            "right",
            clockwise=False
        )

    def move_R_twice(self):

        self._rotate_layer(
            "right",
            clockwise=True
        )

        self._rotate_layer(
            "right",
            clockwise=True
        )

    # ========================================================
    # L MOVES
    # ========================================================

    def move_L(self):

        self._rotate_layer(
            "left",
            clockwise=True
        )

    def move_L_prime(self):

        self._rotate_layer(
            "left",
            clockwise=False
        )

    def move_L_twice(self):

        self._rotate_layer(
            "left",
            clockwise=True
        )

        self._rotate_layer(
            "left",
            clockwise=True
        )

    # ========================================================
    # F MOVES
    # ========================================================

    def move_F(self):

        self._rotate_layer(
            "front",
            clockwise=True
        )

    def move_F_prime(self):

        self._rotate_layer(
            "front",
            clockwise=False
        )

    def move_F_twice(self):

        self._rotate_layer(
            "front",
            clockwise=True
        )

        self._rotate_layer(
            "front",
            clockwise=True
        )

    # ========================================================
    # B MOVES
    # ========================================================

    def move_B(self):

        self._rotate_layer(
            "back",
            clockwise=True
        )

    def move_B_prime(self):

        self._rotate_layer(
            "back",
            clockwise=False
        )

    def move_B_twice(self):

        self._rotate_layer(
            "back",
            clockwise=True
        )

        self._rotate_layer(
            "back",
            clockwise=True
        )

    # ========================================================
    # MOVE DISPATCHER
    # ========================================================

    def move(self, notation):

        if not isinstance(notation, str):

            raise TypeError(
                "Move notation must be a string."
            )

        notation = notation.strip()

        if notation == "":

            raise ValueError(
                "Move notation cannot be empty."
            )

        valid_moves = [

            "U", "U'", "U2",

            "D", "D'", "D2",

            "R", "R'", "R2",

            "L", "L'", "L2",

            "F", "F'", "F2",

            "B", "B'", "B2"
        ]

        if notation not in valid_moves:

            raise ValueError(
                f"Invalid move notation: {notation}"
            )

        # ----------------------------------------------------
        # U
        # ----------------------------------------------------

        if notation == "U":

            self.move_U()

        elif notation == "U'":

            self.move_U_prime()

        elif notation == "U2":

            self.move_U_twice()

        # ----------------------------------------------------
        # D
        # ----------------------------------------------------

        elif notation == "D":

            self.move_D()

        elif notation == "D'":

            self.move_D_prime()

        elif notation == "D2":

            self.move_D_twice()

        # ----------------------------------------------------
        # R
        # ----------------------------------------------------

        elif notation == "R":

            self.move_R()

        elif notation == "R'":

            self.move_R_prime()

        elif notation == "R2":

            self.move_R_twice()

        # ----------------------------------------------------
        # L
        # ----------------------------------------------------

        elif notation == "L":

            self.move_L()

        elif notation == "L'":

            self.move_L_prime()

        elif notation == "L2":

            self.move_L_twice()

        # ----------------------------------------------------
        # F
        # ----------------------------------------------------

        elif notation == "F":

            self.move_F()

        elif notation == "F'":

            self.move_F_prime()

        elif notation == "F2":

            self.move_F_twice()

        # ----------------------------------------------------
        # B
        # ----------------------------------------------------

        elif notation == "B":

            self.move_B()

        elif notation == "B'":

            self.move_B_prime()

        elif notation == "B2":

            self.move_B_twice()

    # ========================================================
    # EXECUTE SEQUENCE
    # ========================================================

    def execute_sequence(self, sequence):

        if not isinstance(sequence, str):

            raise TypeError(
                "Sequence must be a string."
            )

        sequence = sequence.strip()

        # Empty sequence is valid and returns [].

        if sequence == "":

            return []

        moves = sequence.split()

        # Validate everything BEFORE changing the cube.
        valid_moves = [

            "U", "U'", "U2",

            "D", "D'", "D2",

            "R", "R'", "R2",

            "L", "L'", "L2",

            "F", "F'", "F2",

            "B", "B'", "B2"
        ]

        for notation in moves:

            if notation not in valid_moves:

                raise ValueError(
                    f"Invalid move notation: {notation}"
                )

        # Apply sequence.

        for notation in moves:

            self.move(notation)

        # Return parsed sequence.
        return moves

    # ========================================================
    # SOLVED CHECK
    # ========================================================

    def is_solved(self):

        for face in FACE_NAMES:

            stickers = self.faces[face]

            if len(stickers) != 9:

                return False

            if len(set(stickers)) != 1:

                return False

            if stickers[4] != stickers[0]:

                return False

        return True

    # ========================================================
    # SCRAMBLE GENERATOR
    # ========================================================

    def generate_scramble(self, length=20):

        if not isinstance(length, int):

            raise TypeError(
                "Scramble length must be an integer."
            )

        # Stage 05.13 contract:
        # zero and negative lengths are invalid.

        if length <= 0:

            raise ValueError(
                "Scramble length must be greater than 0."
            )

        moves = []

        previous_face = None

        while len(moves) < length:

            face = random.choice(
                VALID_FACE_MOVES
            )

            # Prevent consecutive moves
            # on the same face.

            if face == previous_face:

                continue

            suffix = random.choice([

                "",

                "'",

                "2"
            ])

            moves.append(
                face + suffix
            )

            previous_face = face

        return " ".join(moves)

    # ========================================================
    # APPLY RANDOM SCRAMBLE
    # ========================================================

    def scramble(self, length=20):

        sequence = self.generate_scramble(
            length
        )

        self.execute_sequence(
            sequence
        )

        return sequence

    # ========================================================
    # PRINT CUBE
    # ========================================================

    def print_cube(self):

        print()

        print(
            "========== CUBE =========="
        )

        print("\nUP")

        self._print_face("up")

        print("\nFRONT")

        self._print_face("front")

        print("\nRIGHT")

        self._print_face("right")

        print("\nBACK")

        self._print_face("back")

        print("\nLEFT")

        self._print_face("left")

        print("\nDOWN")

        self._print_face("down")

        print(
            "=========================="
        )

    # ========================================================

    def _print_face(self, face):

        stickers = self.faces[face]

        for row in range(3):

            start = row * 3

            print(
                " ".join(
                    stickers[
                        start:start + 3
                    ]
                )
            )