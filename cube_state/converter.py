from pathlib import Path
import cv2

from vision.grid import extract_grid
from vision.color_detector import detect_color
from config.settings import SCAN_NUMBER
from cube_state.state import CubeState


# ============================================================
# FACE NAMES
# ============================================================

FACE_NAMES = [
    "front",
    "right",
    "back",
    "left",
    "up",
    "down"
]


# ============================================================
# DETECT ONE FACE
# ============================================================

def detect_face(image_path):

    image = cv2.imread(str(image_path))

    if image is None:
        raise RuntimeError(
            f"Could not load image: {image_path}"
        )

    stickers = extract_grid(image)

    colors = []

    for sticker in stickers:

        color, confidence, hsv = detect_color(
            sticker
        )

        colors.append(color)

    return colors


# ============================================================
# LOAD CURRENT CUBE SCAN
# ============================================================

def load_cube_set():

    project_root = (
        Path(__file__).resolve().parent.parent
    )

    folder = (
        project_root
        / "data"
        / "captured_faces"
    )

    # --------------------------------------------------------
    # USE GLOBAL SCAN NUMBER
    # --------------------------------------------------------

    prefix = f"{SCAN_NUMBER:02d}"

    print(
        f"Loading Cube Scan: {prefix}"
    )

    faces = {}

    # --------------------------------------------------------
    # LOAD ALL SIX FACES
    # --------------------------------------------------------

    for face_name in FACE_NAMES:

        image_path = (
            folder
            / f"{prefix}_{face_name}.jpg"
        )

        if not image_path.exists():

            raise FileNotFoundError(
                f"Missing file: {image_path}"
            )

        print(
            f"Reading {prefix}_{face_name}.jpg"
        )

        faces[face_name] = detect_face(
            image_path
        )

    # --------------------------------------------------------
    # CREATE CUBE STATE
    # --------------------------------------------------------

    return CubeState(
        front=faces["front"],
        right=faces["right"],
        back=faces["back"],
        left=faces["left"],
        up=faces["up"],
        down=faces["down"]
    )