import cv2
import numpy as np


# ============================================================
# 1. PREPROCESSING
# ============================================================

def preprocess(sticker):
    """
    Reduce camera noise.
    """

    blurred = cv2.GaussianBlur(
        sticker,
        (5, 5),
        0
    )

    filtered = cv2.medianBlur(
        blurred,
        5
    )

    return filtered


# ============================================================
# 2. CENTER REGION
# ============================================================

def get_center_region(sticker):
    """
    Use only the inner 50% of the sticker.

    This avoids:
    - borders
    - grid lines
    - sticker edges
    """

    h, w = sticker.shape[:2]

    x1 = int(w * 0.25)
    y1 = int(h * 0.25)

    x2 = int(w * 0.75)
    y2 = int(h * 0.75)

    return sticker[y1:y2, x1:x2]


# ============================================================
# 3. CANNY EDGE DETECTION
# ============================================================

def get_edges(sticker):
    """
    Detect edges for debugging/ROI analysis.
    """

    gray = cv2.cvtColor(
        sticker,
        cv2.COLOR_BGR2GRAY
    )

    edges = cv2.Canny(
        gray,
        50,
        150
    )

    return edges


# ============================================================
# 4. HSV VALUES
# ============================================================

def get_hsv_values(sticker):

    # Noise reduction
    filtered = preprocess(sticker)

    # Center ROI
    center = get_center_region(filtered)

    # BGR -> HSV
    hsv = cv2.cvtColor(
        center,
        cv2.COLOR_BGR2HSV
    )

    pixels = hsv.reshape(-1, 3)

    # Remove very dark pixels
    pixels = pixels[
        pixels[:, 2] > 70
    ]

    if len(pixels) == 0:
        return None

    # Median is resistant to noise
    h, s, v = np.median(
        pixels,
        axis=0
    )

    return (
        float(h),
        float(s),
        float(v)
    )


# ============================================================
# 5. COLOR CLASSIFICATION
# ============================================================


def classify_color(h, s, v):

    

    if s < 100:
        return "W"

    # ========================================================
    # RED
    # ========================================================
    

    if h < 7 or h > 170:
        return "R"

    # ========================================================
    # ORANGE
    # ========================================================

    if 7 <= h < 18:
        return "O"

    # ========================================================
    # YELLOW
    # ========================================================

    if 18 <= h < 35:
        return "Y"

    # ========================================================
    # GREEN
    # ========================================================

    if 35 <= h < 85:
        return "G"

    # ========================================================
    # BLUE
    # ========================================================

    if 85 <= h < 140:
        return "B"

    return "?"


# ============================================================
# 6. HUE DISTANCE
# ============================================================

def hue_distance(h1, h2):

    diff = abs(h1 - h2)

    return min(
        diff,
        180 - diff
    )


# ============================================================
# 7. CONFIDENCE
# ============================================================

def calculate_confidence(
    h,
    s,
    v,
    color
):

    if color == "?":
        return 0.0

    centers = {
        "R": 0,
        "O": 11,
        "Y": 27,
        "G": 60,
        "B": 112
    }

    # WHITE
    if color == "W":

        saturation_score = (
            1 - s / 255
        )

        saturation_score = max(
            0,
            min(
                1,
                saturation_score
            )
        )

        brightness_score = (
            (v - 80) / 100
        )

        brightness_score = max(
            0,
            min(
                1,
                brightness_score
            )
        )

        confidence = (
            0.75 * saturation_score +
            0.25 * brightness_score
        )

        return max(
            0,
            min(
                1,
                confidence
            )
        )

    # COLORED STICKER
    center = centers[color]

    distance = hue_distance(
        h,
        center
    )

    hue_widths = {
        "R": 10,
        "O": 10,
        "Y": 12,
        "G": 30,
        "B": 30
    }

    width = hue_widths[color]

    hue_score = (
        1 - distance / width
    )

    hue_score = max(
        0,
        min(
            1,
            hue_score
        )
    )

    saturation_score = (
        (s - 80) / 120
    )

    saturation_score = max(
        0,
        min(
        1,
        saturation_score
        )
    )

    brightness_score = (
        (v - 50) / 100
    )

    brightness_score = max(
        0,
        min(
            1,
            brightness_score
        )
    )

    confidence = (
        0.65 * hue_score +
        0.25 * saturation_score +
        0.10 * brightness_score
    )

    return max(
        0,
        min(
            1,
            confidence
        )
    )


# ============================================================
# 8. COLOR DETECTOR
# ============================================================

def detect_color(
    sticker,
    debug=False
):

    hsv_values = get_hsv_values(
        sticker
    )

    if hsv_values is None:

        return (
            "?",
            0.0,
            None
        )

    h, s, v = hsv_values

    color = classify_color(
        h,
        s,
        v
    )

    confidence = calculate_confidence(
        h,
        s,
        v,
        color
    )

    if debug:

        print(
            f"HSV=({h:.1f}, "
            f"{s:.1f}, "
            f"{v:.1f}) "
            f"| Color={color} "
            f"| Confidence="
            f"{confidence * 100:.1f}%"
        )

    return (
        color,
        confidence,
        hsv_values
    )


# ============================================================
# 9. DEBUG VISUALS
# ============================================================

def get_debug_views(sticker):

    # Preprocessed image
    filtered = preprocess(sticker)

    # Center ROI
    center = get_center_region(
        filtered
    )

    # Canny edges
    edges = get_edges(
        filtered
    )

    return (
        filtered,
        center,
        edges
    )