import cv2

from config.settings import (
    CAMERA_INDEX,
    FRAME_WIDTH,
    FRAME_HEIGHT
)


class Camera:

    def __init__(self):
        
        self.camera = None

    def start(self):

        self.camera = cv2.VideoCapture(
            CAMERA_INDEX,
            cv2.CAP_DSHOW
        )

        if not self.camera.isOpened():

            raise RuntimeError(
                "Could not open camera."
            )

        self.camera.set(
            cv2.CAP_PROP_FRAME_WIDTH,
            FRAME_WIDTH
        )

        self.camera.set(
            cv2.CAP_PROP_FRAME_HEIGHT,
            FRAME_HEIGHT
        )

    def read(self):

        if self.camera is None:

            raise RuntimeError(
                "Camera has not been started."
            )

        ret, frame = self.camera.read()

        if not ret:

            return None

        return frame

    def release(self):

        if self.camera is not None:

            self.camera.release()

        cv2.destroyAllWindows()