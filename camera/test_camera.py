import cv2

from camera.camera import Camera
from camera.capture import FaceCapture

from config.settings import (
    WINDOW_NAME,
    CAPTURE_KEY,
    EXIT_KEY
)


def main():

    camera = Camera()
    capture = FaceCapture()

    camera.start()

    print(
        f"Current face: "
        f"{capture.get_current_face().upper()}"
    )

    while True:

        raw_frame = camera.read()

        if raw_frame is None:
            break

        display_frame = raw_frame.copy()

        # Cube guide
        display_frame = (
            capture.draw_cube_guide(
                display_frame
            )
        )

        # Face information
        display_frame = (
            capture.draw_status(
                display_frame
            )
        )

        cv2.imshow(
            WINDOW_NAME,
            display_frame
        )

        key = cv2.waitKey(1) & 0xFF

        # Capture
        if key == CAPTURE_KEY:

            capture.save(
                raw_frame
            )

        # Quit
        elif key == EXIT_KEY:

            break

    camera.release()


if __name__ == "__main__":
    main()