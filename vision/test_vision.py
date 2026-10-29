import cv2
from pathlib import Path

from grid import extract_grid
from color_detector import detect_color


def main():

    print("=" * 30)
    print("CubeMind AI - Vision Test")
    print("=" * 30)

    # --------------------------------------------------
    # IMAGE PATH
    # --------------------------------------------------

    project_root = Path(__file__).resolve().parent.parent

    image_path = (
        project_root
        / "data"
        / "captured_faces"
        / "01_front.jpg"
    )

    print()
    print("Loading:")
    print(image_path)

    # --------------------------------------------------
    # LOAD IMAGE
    # --------------------------------------------------

    image = cv2.imread(
        str(image_path)
    )

    if image is None:

        print()
        print("ERROR:")
        print("Could not load image.")

        return

    print()
    print(
        "Image loaded:",
        image.shape
    )

    # --------------------------------------------------
    # CREATE DISPLAY IMAGE
    # --------------------------------------------------

    display = image.copy()

    height, width = image.shape[:2]

    cell_width = width // 3
    cell_height = height // 3

    # --------------------------------------------------
    # EXTRACT 3x3 GRID
    # --------------------------------------------------

    stickers = extract_grid(image)

    colors = []

    print()
    print("=" * 60)
    print("HSV DEBUG")
    print("=" * 60)

    # --------------------------------------------------
    # PROCESS EACH STICKER
    # --------------------------------------------------

    for index, sticker in enumerate(stickers):

        # Detect
        color, confidence, hsv = detect_color(
            sticker
        )

        colors.append(color)

        # Row / column
        row = index // 3
        col = index % 3

        # Position
        x1 = col * cell_width
        y1 = row * cell_height

        x2 = (col + 1) * cell_width
        y2 = (row + 1) * cell_height

        # --------------------------------------------------
        # HSV DEBUG
        # --------------------------------------------------

        if hsv is not None:

            h, s, v = hsv

            print(
                f"Sticker {index + 1}: "
                f"HSV=("
                f"{h:.1f}, "
                f"{s:.1f}, "
                f"{v:.1f}"
                f") | "
                f"Color={color} | "
                f"Confidence="
                f"{confidence * 100:.1f}%"
            )

        else:

            print(
                f"Sticker {index + 1}: "
                f"HSV=UNKNOWN | "
                f"Color=?"
            )

        # --------------------------------------------------
        # DRAW GRID
        # --------------------------------------------------

        cv2.rectangle(
            display,
            (x1, y1),
            (x2, y2),
            (0, 255, 0),
            2
        )

        # --------------------------------------------------
        # TEXT
        # --------------------------------------------------

        label = (
            f"{color} "
            f"{confidence * 100:.0f}%"
        )

        text_x = x1 + 10
        text_y = y1 + 30

        cv2.putText(
            display,
            str(label),
            (text_x, text_y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )

    # --------------------------------------------------
    # PRINT RESULT
    # --------------------------------------------------

    print("=" * 60)

    print()
    print("Detected 3x3:")
    print()

    for row in range(3):

        print(
            colors[
                row * 3:
                (row + 1) * 3
            ]
        )

    # --------------------------------------------------
    # SHOW IMAGE
    # --------------------------------------------------

    cv2.imshow(
        "CubeMind AI - Vision Test",
        display
    )

    print()
    print("Press Q to close.")

    # --------------------------------------------------
    # WAIT
    # --------------------------------------------------

    while True:

        key = cv2.waitKey(1) & 0xFF

        if key == ord("q"):

            break

    cv2.destroyAllWindows()


if __name__ == "__main__":

    main()