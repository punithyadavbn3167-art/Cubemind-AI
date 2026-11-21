
# CubeMind AI - Part 07.3
# Mathematical feature extraction from Rubik's Cube states

from math import sqrt

from ai.features.sticker_encoder import (
    validate_state,
    encode_state,
)

# The state order must match simulator.FACE_NAMES
FACE_ORDER = ("front", "right", "back", "left", "up", "down")

# Each face has a known solved-state center color.
SOLVED_FACE_COLORS = {
    "front": "F",
    "right": "R",
    "back": "B",
    "left": "L",
    "up": "U",
    "down": "D",
}

# Stable order for numerical ML input.
FEATURE_NAMES = (
    "misplaced_stickers",
    "correct_stickers",
    "front_misplaced",
    "right_misplaced",
    "back_misplaced",
    "left_misplaced",
    "up_misplaced",
    "down_misplaced",
    "max_face_misplaced",
    "mean_face_misplaced",
    "std_face_misplaced",
)

ENGINEERED_FEATURE_COUNT = len(FEATURE_NAMES)
ML_FEATURE_COUNT = 324 + ENGINEERED_FEATURE_COUNT


def extract_features(state):
    """
    Extract numerical features from a 54-sticker cube state.

    State order:
    front -> right -> back -> left -> up -> down

    Returns a dictionary containing 11 numerical features.
    """

    validate_state(state)

    face_mismatches = {}

    for face_index, face_name in enumerate(FACE_ORDER):
        start = face_index * 9
        end = start + 9

        face_stickers = state[start:end]
        solved_color = SOLVED_FACE_COLORS[face_name]

        mismatches = sum(
            sticker != solved_color
            for sticker in face_stickers
        )

        face_mismatches[face_name] = mismatches

    misplaced = sum(face_mismatches.values())
    correct = 54 - misplaced

    mismatch_values = list(face_mismatches.values())

    max_mismatch = max(mismatch_values)
    mean_mismatch = sum(mismatch_values) / 6

    variance = sum(
        (value - mean_mismatch) ** 2
        for value in mismatch_values
    ) / 6

    std_mismatch = sqrt(variance)

    features = {
        "misplaced_stickers": misplaced,
        "correct_stickers": correct,
        "front_misplaced": face_mismatches["front"],
        "right_misplaced": face_mismatches["right"],
        "back_misplaced": face_mismatches["back"],
        "left_misplaced": face_mismatches["left"],
        "up_misplaced": face_mismatches["up"],
        "down_misplaced": face_mismatches["down"],
        "max_face_misplaced": max_mismatch,
        "mean_face_misplaced": mean_mismatch,
        "std_face_misplaced": std_mismatch,
    }

    return features


def features_to_vector(features):
    """
    Convert the feature dictionary into a stable numerical list.
    """

    missing = [
        name for name in FEATURE_NAMES
        if name not in features
    ]

    if missing:
        raise ValueError(
            f"Missing required features: {missing}"
        )

    vector = [float(features[name]) for name in FEATURE_NAMES]

    return vector


def build_ml_feature_vector(state):
    """
    Combine 324 one-hot sticker features with 11 engineered features.

    Output size: 335 numerical features.
    """

    sticker_features = encode_state(state)
    engineered_features = features_to_vector(
        extract_features(state)
    )

    combined = sticker_features + engineered_features

    if len(combined) != ML_FEATURE_COUNT:
        raise RuntimeError("Unexpected ML feature vector size.")

    return combined
