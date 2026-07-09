import cv2
import numpy as np


def embed_watermark_lsb(image, watermark):
    watermark_resized = cv2.resize(watermark, (image.shape[1], image.shape[0]))

    _, watermark_binary = cv2.threshold(
        watermark_resized, 127, 1, cv2.THRESH_BINARY
    )

    watermarked_image = image.copy()
    for i in range(image.shape[0]):
        for j in range(image.shape[1]):
            watermarked_image[i, j]  = image[i, j] & 0xFE   # clear LSB
            watermarked_image[i, j] |= watermark_binary[i, j]  # set LSB

    return watermarked_image


def extract_watermark_lsb(watermarked_image):
    extracted_watermark = np.zeros_like(watermarked_image)
    for i in range(watermarked_image.shape[0]):
        for j in range(watermarked_image.shape[1]):
            extracted_watermark[i, j] = watermarked_image[i, j] & 0x01

    extracted_watermark *= 255   # scale 0/1 → 0/255 for visibility
    return extracted_watermark


# ── Guard: prevents auto-execution on import ─────────────────────────────────
if __name__ == "__main__":
    image     = cv2.imread('breast_cancer_image.jpg', cv2.IMREAD_GRAYSCALE)
    watermark = cv2.imread('watermark.png',           cv2.IMREAD_GRAYSCALE)

    result    = embed_watermark_lsb(image, watermark)
    cv2.imwrite('watermarked_image_lsb.png', result)

    extracted = extract_watermark_lsb(result)
    cv2.imwrite('extracted_watermark_lsb.png', extracted)