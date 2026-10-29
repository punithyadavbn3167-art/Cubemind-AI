from pathlib import Path
import cv2

from vision.grid import extract_grid
from vision.color_detector import detect_color
from config.settings import SCAN_NUMBER
from validation.validator import validate_cube


FACE_NAMES = [
    "front",
    "right",
    "back",
    "left",
    "up",
    "down"
]

# ============================================================
# SELECT WHICH SCAN TO VALIDATE
# ============================================================




def detect_face(image_path):

    image = cv2.imread(
        str(image_path)
    )

    if image is None:

        print(
            f"ERROR: Could not load "
            f"{image_path}"
        )

        return []

    stickers = extract_grid(
        image
    )

    colors = []

    for sticker in stickers:

        color, confidence, hsv = (
            detect_color(sticker)
        )

        colors.append(color)

    return colors


def main():

    print("=" * 60)
    print("CubeMind AI - Validation Test")
    print("=" * 60)

    project_root = (
        Path(__file__).resolve().parent.parent
    )

    folder = (
        project_root
        / "data"
        / "captured_faces"
    )

    # Convert 7 → "07"
    prefix = f"{SCAN_NUMBER:02d}"

    print()
    print(
        f"Checking Scan: {prefix}"
    )

    faces = {}

    # --------------------------------------------------
    # READ ALL SIX FACES
    # --------------------------------------------------

    for face_name in FACE_NAMES:

        image_path = (
            folder
            / f"{prefix}_{face_name}.jpg"
        )

        print()
        print(
            f"Reading: "
            f"{prefix}_{face_name}.jpg"
        )

        colors = detect_face(
            image_path
        )

        faces[face_name] = colors

        print(
            f"Detected: "
            f"{len(colors)} stickers"
        )

    # --------------------------------------------------
    # VALIDATE
    # --------------------------------------------------

    valid = validate_cube(
        faces
    )

    print()

    if valid:

        print(
            "✓ Validation test PASSED"
        )

    else:

        print(
            "✗ Validation test FAILED"
        )


if __name__ == "__main__":
    main()