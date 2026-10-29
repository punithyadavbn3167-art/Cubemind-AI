import cv2

from grid import extract_grid
from color_detector import detect_color


def scan_face(filename):

    image = cv2.imread(filename)

    if image is None:

        raise FileNotFoundError(
            f"Could not load image: {filename}"
        )

    stickers = extract_grid(image)

    colors = []

    print()
    print("=" * 50)
    print("HSV DEBUG")
    print("=" * 50)

    for i, sticker in enumerate(stickers):

        color, confidence, hsv = detect_color(
            sticker
        )

        colors.append(color)

        if hsv is not None:

            h, s, v = hsv

            print(
                f"Sticker {i + 1}: "
                f"HSV=({h:.1f}, "
                f"{s:.1f}, "
                f"{v:.1f}) | "
                f"Color={color} | "
                f"Confidence="
                f"{confidence * 100:.1f}%"
            )

        else:

            print(
                f"Sticker {i + 1}: "
                f"UNKNOWN"
            )

    print("=" * 50)

    return colors