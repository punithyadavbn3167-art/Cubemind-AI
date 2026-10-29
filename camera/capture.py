import os
import cv2

from config.settings import SAVE_DIRECTORY


class FaceCapture:

    def __init__(self):

        # Face order
        self.face_names = [
            "front",
            "right",
            "back",
            "left",
            "up",
            "down"
        ]

        # Current face inside the scan
        self.face_index = 0

        # Find next scan number
        self.scan_number = self.get_next_scan_number()

        # Create folder
        os.makedirs(
            SAVE_DIRECTORY,
            exist_ok=True
        )

    # ============================================================
    # FIND NEXT SCAN NUMBER
    # ============================================================

    def get_next_scan_number(self):

        files = os.listdir(
            SAVE_DIRECTORY
        )

        scan_numbers = []

        for filename in files:

            if not filename.endswith(".jpg"):
                continue

            try:

                number = int(
                    filename.split("_")[0]
                )

                scan_numbers.append(number)

            except ValueError:
                pass

        if len(scan_numbers) == 0:
            return 1

        return max(scan_numbers) + 1

    # ============================================================
    # CURRENT FACE
    # ============================================================

    def get_current_face(self):

        if self.face_index >= 6:
            return "COMPLETE"

        return self.face_names[
            self.face_index
        ]

    # ============================================================
    # DRAW STATUS ON CAMERA
    # ============================================================

    def draw_status(self, frame):

        current_face = self.get_current_face()

        # --------------------------------
        # Current face
        # --------------------------------

        cv2.putText(
            frame,
            f"CAPTURING: {current_face.upper()}",
            (40, 60),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.2,
            (0, 255, 0),
            3
        )

        # --------------------------------
        # Scan number
        # --------------------------------

        cv2.putText(
            frame,
            f"SCAN: {self.scan_number:02d}",
            (40, 100),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2
        )

        # --------------------------------
        # Face number
        # --------------------------------

        cv2.putText(
            frame,
            f"FACE: {self.face_index + 1}/6",
            (40, 135),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2
        )

        # --------------------------------
        # Instructions
        # --------------------------------

        cv2.putText(
            frame,
            "S = Capture",
            (40, 170),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        cv2.putText(
            frame,
            "Q = Quit",
            (40, 205),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        return frame

    # ============================================================
    # DRAW CUBE GUIDE
    # ============================================================

    def draw_cube_guide(self, frame):

        height, width = frame.shape[:2]

        box_size = 360

        center_x = width // 2
        center_y = height // 2

        x1 = center_x - box_size // 2
        y1 = center_y - box_size // 2

        x2 = center_x + box_size // 2
        y2 = center_y + box_size // 2

        # Outer square

        cv2.rectangle(
            frame,
            (x1, y1),
            (x2, y2),
            (0, 255, 0),
            3
        )

        # 3x3 grid

        cell_size = box_size // 3

        for i in range(1, 3):

            x = x1 + i * cell_size

            cv2.line(
                frame,
                (x, y1),
                (x, y2),
                (0, 255, 0),
                1
            )

            y = y1 + i * cell_size

            cv2.line(
                frame,
                (x1, y),
                (x2, y),
                (0, 255, 0),
                1
            )

        return frame

    # ============================================================
    # SAVE CURRENT FACE
    # ============================================================

    def save(self, frame):

        if self.face_index >= 6:

            print(
                "[CAMERA] Scan already complete."
            )

            return None

        # --------------------------------
        # Frame dimensions
        # --------------------------------

        height, width = frame.shape[:2]

        box_size = 360

        center_x = width // 2
        center_y = height // 2

        x1 = center_x - box_size // 2
        y1 = center_y - box_size // 2

        x2 = center_x + box_size // 2
        y2 = center_y + box_size // 2

        # --------------------------------
        # Crop cube only
        # --------------------------------

        cube_image = frame[
            y1:y2,
            x1:x2
        ]

        # --------------------------------
        # Face name
        # --------------------------------

        face_name = self.face_names[
            self.face_index
        ]

        # --------------------------------
        # IMPORTANT:
        # scan number + face name
        # --------------------------------

        filename = os.path.join(
            SAVE_DIRECTORY,
            f"{self.scan_number:02d}_{face_name}.jpg"
        )

        # --------------------------------
        # Save
        # --------------------------------

        success = cv2.imwrite(
            filename,
            cube_image
        )

        if not success:

            print(
                "[CAMERA] Failed to save image."
            )

            return None

        # --------------------------------
        # Console
        # --------------------------------

        print()
        print("=" * 50)
        print("CUBE FACE SAVED")
        print("=" * 50)

        print(
            f"Scan : {self.scan_number:02d}"
        )

        print(
            f"Face : {face_name.upper()}"
        )

        print(
            f"File : {filename}"
        )

        print(
            f"Size : {cube_image.shape}"
        )

        print("=" * 50)

        # --------------------------------
        # Show saved cube
        # --------------------------------

        saved_image = cv2.imread(
            filename
        )

        if saved_image is not None:

            cv2.imshow(
                f"Saved Cube - "
                f"{self.scan_number:02d} "
                f"{face_name.upper()}",
                saved_image
            )

        

        self.face_index += 1

       

        if self.face_index < 6:

            next_face = self.get_current_face()

            print(
                f"[CAMERA] Next face: "
                f"{next_face.upper()}"
            )

        else:

            print()
            
            print("SCAN COMPLETE")
            

            print(
                f"Scan {self.scan_number:02d}"
            )

            print()
            print(
                f"{self.scan_number:02d}_front.jpg"
            )

            print(
                f"{self.scan_number:02d}_right.jpg"
            )

            print(
                f"{self.scan_number:02d}_back.jpg"
            )

            print(
                f"{self.scan_number:02d}_left.jpg"
            )

            print(
                f"{self.scan_number:02d}_up.jpg"
            )

            print(
                f"{self.scan_number:02d}_down.jpg"
            )

            print("=" * 50)

        return filename

    # ============================================================
    # START NEXT SCAN
    # ============================================================

    def start_next_scan(self):

        self.scan_number += 1

        self.face_index = 0

        print()
        print(
            f"[CAMERA] Starting scan "
            f"{self.scan_number:02d}"
        )

