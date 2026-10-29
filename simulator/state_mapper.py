# ============================================================
# CubeMind AI
# Stage 05.11 - CubeState → Simulator Mapping
# ============================================================


from cube_state.state import CubeState


# ============================================================
# FACE NAMES
# ============================================================

REAL_FACE_NAMES = [
    "front",
    "right",
    "back",
    "left",
    "up",
    "down"
]


SIMULATOR_FACE_NAMES = [
    "front",
    "right",
    "back",
    "left",
    "up",
    "down"
]


# ============================================================
# COLOR → SIMULATOR SYMBOL
# ============================================================

def color_to_face_symbol(
    color,
    center_colors
):
    """
    Convert a real cube color into
    the simulator face symbol.

    Example:

        Y → F
        G → R
        W → B
        B → L
        R → U
        O → D
    """

    if color not in center_colors:

        raise ValueError(
            f"Unknown cube color: {color}"
        )

    return center_colors[color]


# ============================================================
# CREATE COLOR MAPPING
# ============================================================

def create_color_mapping(cube_state):
    """
    Create mapping from physical cube colors
    to simulator face symbols.

    The center sticker determines the
    identity of each physical face.
    """

    center_colors = {}

    for face_name in REAL_FACE_NAMES:

        colors = getattr(
            cube_state,
            face_name
        )

        # ----------------------------------------------------
        # Each face must contain 9 stickers
        # ----------------------------------------------------

        if len(colors) != 9:

            raise ValueError(
                f"{face_name} must contain "
                f"exactly 9 stickers."
            )

        # ----------------------------------------------------
        # Center sticker
        # ----------------------------------------------------

        center_color = colors[4]

        # ----------------------------------------------------
        # Unknown center
        # ----------------------------------------------------

        if center_color == "?":

            raise ValueError(
                f"Unknown center color "
                f"on {face_name}."
            )

        # ----------------------------------------------------
        # Duplicate center
        # ----------------------------------------------------

        if center_color in center_colors:

            raise ValueError(
                f"Duplicate center color: "
                f"{center_color}"
            )

        # ----------------------------------------------------
        # Example:
        #
        # front → F
        # right → R
        # back  → B
        # left  → L
        # up    → U
        # down  → D
        # ----------------------------------------------------

        center_colors[
            center_color
        ] = face_name[0].upper()

    return center_colors


# ============================================================
# CUBESTATE → SIMULATOR STATE
# ============================================================

def cube_state_to_simulator_state(
    cube_state
):
    """
    Convert CubeState color representation
    into simulator face-symbol representation.
    """

    # --------------------------------------------------------
    # Type check
    # --------------------------------------------------------

    if not isinstance(
        cube_state,
        CubeState
    ):

        raise TypeError(
            "Expected CubeState object."
        )

    # --------------------------------------------------------
    # Create color mapping
    # --------------------------------------------------------

    color_mapping = create_color_mapping(
        cube_state
    )

    simulator_state = {}

    # --------------------------------------------------------
    # Convert all six faces
    # --------------------------------------------------------

    for face_name in REAL_FACE_NAMES:

        colors = getattr(
            cube_state,
            face_name
        )

        converted = []

        # ----------------------------------------------------
        # Convert each sticker
        # ----------------------------------------------------

        for color in colors:

            if color not in color_mapping:

                raise ValueError(
                    f"Color {color} "
                    f"cannot be mapped."
                )

            converted.append(
                color_mapping[color]
            )

        simulator_state[
            face_name
        ] = converted

    return simulator_state


# ============================================================
# CUBESTATE → CUBE OBJECT
# ============================================================

def cube_state_to_cube(
    cube_state,
    cube
):
    """
    Load a CubeState directly into
    a simulator Cube object.
    """

    simulator_state = (
        cube_state_to_simulator_state(
            cube_state
        )
    )

    cube.set_state(
        simulator_state
    )

    return cube