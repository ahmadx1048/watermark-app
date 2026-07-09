import cv2
import numpy as np
import pywt


def apply_dwt(image):
    coeffs = pywt.dwt2(image, 'haar')
    LL, (LH, HL, HH) = coeffs
    return LL, LH, HL, HH, coeffs


def apply_idwt(coeffs):
    return pywt.idwt2(coeffs, 'haar')


def embed_watermark_dwt(image, watermark, alpha=0.1):
    LL, LH, HL, HH, coeffs = apply_dwt(image)

    watermark_resized  = cv2.resize(watermark, (LL.shape[1], LL.shape[0]))
    LL_watermarked     = LL + alpha * watermark_resized

    coeffs_watermarked = (LL_watermarked, (LH, HL, HH))
    watermarked_image  = apply_idwt(coeffs_watermarked)

    return watermarked_image


def extract_watermark_dwt(watermarked_image, original_image, alpha=0.1):
    LL_watermarked, _, _, _, _ = apply_dwt(watermarked_image)
    LL_original,    _, _, _, _ = apply_dwt(original_image)

    extracted_watermark = (LL_watermarked - LL_original) / alpha
    return extracted_watermark


# ── Guard: prevents auto-execution on import ─────────────────────────────────
if __name__ == "__main__":
    image     = cv2.imread('breast_cancer_image.jpg', cv2.IMREAD_GRAYSCALE)
    watermark = cv2.imread('watermark.png',           cv2.IMREAD_GRAYSCALE)

    result = embed_watermark_dwt(image, watermark, alpha=0.01)
    cv2.imwrite('watermarked_image_dwt.png', np.uint8(np.clip(result, 0, 255)))

    extracted = extract_watermark_dwt(result, image, alpha=0.01)
    cv2.imwrite('extracted_watermark_dwt.png', extracted)
