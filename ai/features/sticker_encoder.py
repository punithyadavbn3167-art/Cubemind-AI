
# ============================================================
# CubeMind AI
# Part 07.2 - Sticker State Encoder
# ============================================================

# Must match the simulator's six face-color symbols.
COLOR_ORDER = ("F", "R", "B", "L", "U", "D")

COLOR_TO_INDEX = {
    color: index
    for index, color in enumerate(COLOR_ORDER)
}

STICKER_COUNT = 54
FEATURE_COUNT = STICKER_COUNT * len(COLOR_ORDER)


def validate_state(state):
    """Validate a 54-sticker cube state."""

    if not isinstance(state, str):
        raise TypeError("State must be a string.")

    if len(state) != STICKER_COUNT:
        raise ValueError(
            "Cube state must contain exactly 54 stickers."
        )

    if any(color not in COLOR_TO_INDEX for color in state):
        raise ValueError(
            "Cube state contains an unknown color."
        )

    for color in COLOR_ORDER:
        if state.count(color) != 9:
            raise ValueError(
                f"Expected exactly 9 stickers of color {color}."
            )

    return True


def encode_state(state):
    """
    Convert a 54-character state into
    a 324-dimensional one-hot feature vector.
    """

    validate_state(state)

    features = []

    for color in state:

        color_index = COLOR_TO_INDEX[color]

        one_hot = [0] * len(COLOR_ORDER)

        one_hot[color_index] = 1

        features.extend(one_hot)

    return features


def decode_features(features):
    """
    Convert a 324-dimensional one-hot vector
    back into its 54-character representation.
    """

    if len(features) != FEATURE_COUNT:
        raise ValueError(
            "Expected exactly 324 features."
        )

    state = []

    for index in range(0, FEATURE_COUNT, 6):

        block = features[index:index + 6]

        if any(value not in (0, 1) for value in block):
            raise ValueError(
                "One-hot features must contain only 0 or 1."
            )

        if sum(block) != 1:
            raise ValueError(
                "Each sticker must have exactly one active color."
            )

        color_index = block.index(1)

        state.append(COLOR_ORDER[color_index])

    decoded = "".join(state)

    validate_state(decoded)

    return decoded


def encode_records(records):
    """
    Encode dataset records while retaining their labels.
    """

    encoded_records = []

    for record in records:

        features = encode_state(record["state"])

        encoded_records.append({
            "features": features,
            "distance": record["distance"],
            "label_type": record["label_type"]
        })

    return encoded_records
