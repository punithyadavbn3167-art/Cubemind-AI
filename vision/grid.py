import cv2


def extract_grid(image):

    height, width = image.shape[:2]

    cell_width = width // 3
    cell_height = height // 3

    stickers = []

    for row in range(3):

        for col in range(3):

            x1 = col * cell_width
            y1 = row * cell_height

            x2 = (col + 1) * cell_width
            y2 = (row + 1) * cell_height

            sticker = image[
                y1:y2,
                x1:x2
            ]

            stickers.append(sticker)

    return stickers