from collections import Counter


# ============================================================
# EXPECTED COLOR COUNT
# ============================================================

EXPECTED_COLORS = {
    "W": 9,
    "Y": 9,
    "R": 9,
    "O": 9,
    "B": 9,
    "G": 9
}


# ============================================================
# VALIDATE CENTER COLORS
# ============================================================

def validate_centers(faces):

    print()
    print("CENTER COLOR VALIDATION")
    print("-" * 40)

    centers = {}

    for face_name, colors in faces.items():

        # Each face must contain 9 stickers
        if len(colors) != 9:

            print(
                f"{face_name.upper():6} : "
                f"Cannot check center ✗"
            )

            return False

       

        center_color = colors[4]

        centers[face_name] = center_color

        print(
            f"{face_name.upper():6} : "
            f"{center_color}"
        )

    # --------------------------------------------------------
    # CHECK UNKNOWN CENTER
    # --------------------------------------------------------

    if "?" in centers.values():

        print()
        print(
            " Unknown center color detected"
        )

        return False

    # --------------------------------------------------------
    # CHECK SIX UNIQUE CENTER COLORS
    # --------------------------------------------------------

    unique_colors = set(
        centers.values()
    )

    if len(unique_colors) != 6:

        print()
        print(
            " Center colors are not unique"
        )

        print(
            f"Unique centers: "
            f"{len(unique_colors)}/6"
        )

        return False

    print()
    print(
        " Six unique center colors detected"
    )

    return True


# ============================================================
# VALIDATE COMPLETE CUBE
# ============================================================

def validate_cube(faces):

    print()
    print("=" * 60)
    print("CUBEMIND AI - CUBE VALIDATION")
    print("=" * 60)

    all_colors = []

    # ========================================================
    # CHECK EACH FACE
    # ========================================================

    print()
    print("FACE STICKER COUNT")
    print("-" * 40)

    face_valid = True

    for face_name, colors in faces.items():

        count = len(colors)

        if count == 9:

            print(
                f"{face_name.upper():6} : "
                f"{count}/9  "
            )

        else:

            print(
                f"{face_name.upper():6} : "
                f"{count}/9  "
            )

            face_valid = False

        all_colors.extend(colors)

    # ========================================================
    # TOTAL STICKERS
    # ========================================================

    print()
    print("-" * 40)

    total = len(all_colors)

    if total == 54:

        print(
            f"Total stickers: "
            f"{total}/54 "
        )

    else:

        print(
            f"Total stickers: "
            f"{total}/54 "
        )

        face_valid = False

    # ========================================================
    # COLOR COUNT
    # ========================================================

    counts = Counter(
        all_colors
    )

    print()
    print("COLOR COUNT")
    print("-" * 40)

    color_valid = True

    color_names = {
        "W": "White",
        "Y": "Yellow",
        "R": "Red",
        "O": "Orange",
        "B": "Blue",
        "G": "Green"
    }

    for color, expected in EXPECTED_COLORS.items():

        actual = counts.get(
            color,
            0
        )

        name = color_names[color]

        if actual == expected:

            print(
                f"{name:7} : "
                f"{actual}/9 ✓"
            )

        else:

            print(
                f"{name:7} : "
                f"{actual}/9 ✗"
            )

            color_valid = False

    # ========================================================
    # UNKNOWN COLORS
    # ========================================================

    unknown = counts.get(
        "?",
        0
    )

    if unknown > 0:

        print()
        print(
            f"Unknown stickers: "
            f"{unknown} "
        )

        color_valid = False

    # ========================================================
    # CENTER VALIDATION
    # ========================================================

    center_valid = validate_centers(
        faces
    )

    # ========================================================
    # FINAL RESULT
    # ========================================================

    print()
    print("=" * 60)
    print("FINAL VALIDATION")
    print("=" * 60)

    if (
        face_valid
        and color_valid
        and center_valid
        and total == 54
    ):

        print()
        print(
            " 54 stickers detected"
        )

        print(
            " Every face contains 9 stickers"
        )

        print(
            " Every color occurs exactly 9 times"
        )

        print(
            " Six unique center colors detected"
        )

        print()
        print(
            "CUBE STATE: VALID"
        )

        return True

    else:

        print()
        print(
            "CUBE STATE: INVALID"
        )

        return False