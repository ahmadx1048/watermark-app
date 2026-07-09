import cv2
import numpy as np


def embed_watermark(image, watermark, alpha=0.1):
    if len(image.shape) == 3:
        image     = cv2.cvtColor(image,     cv2.COLOR_BGR2GRAY)
    if len(watermark.shape) == 3:
        watermark = cv2.cvtColor(watermark, cv2.COLOR_BGR2GRAY)

    image = image.astype(np.float64)
    watermark_resized = cv2.resize(
        watermark, (image.shape[1], image.shape[0])
    ).astype(np.float64)
    watermark_resized -= 127.5

    dft_image            = np.fft.fft2(image)
    dft_shifted_image    = np.fft.fftshift(dft_image)

    dft_watermark        = np.fft.fft2(watermark_resized)
    dft_shifted_watermark = np.fft.fftshift(dft_watermark)

    dft_embedded         = dft_shifted_image + alpha * dft_shifted_watermark

    idft_shifted         = np.fft.ifftshift(dft_embedded)
    watermarked_image    = np.fft.ifft2(idft_shifted)
    # The inverse should be real-valued; keep the real part and drop
    # only tiny numerical noise instead of folding negatives with abs().
    watermarked_image    = np.real(watermarked_image)

    return watermarked_image


def extract_watermark(watermarked_image, original_image, alpha=0.1):
    watermarked_image = watermarked_image.astype(np.float64)
    original_image = original_image.astype(np.float64)

    dft_watermarked          = np.fft.fft2(watermarked_image)
    dft_shifted_watermarked  = np.fft.fftshift(dft_watermarked)

    dft_original             = np.fft.fft2(original_image)
    dft_shifted_original     = np.fft.fftshift(dft_original)

    dft_extracted            = (dft_shifted_watermarked - dft_shifted_original) / alpha

    idft_shifted             = np.fft.ifftshift(dft_extracted)
    extracted_watermark      = np.fft.ifft2(idft_shifted)
    extracted_watermark      = np.real(extracted_watermark) + 127.5

    return extracted_watermark


# ── Guard: prevents auto-execution on import ─────────────────────────────────
if __name__ == "__main__":
    image     = cv2.imread('breast_cancer_image.jpg', cv2.IMREAD_GRAYSCALE)
    watermark = cv2.imread('watermark.png',           cv2.IMREAD_GRAYSCALE)

    result = embed_watermark(image, watermark, alpha=0.01)
    cv2.imwrite('watermarked_image.png', np.clip(result, 0, 255).astype(np.uint8))

    extracted = extract_watermark(result, image, alpha=0.01)
    cv2.imwrite('extracted_watermark.png', np.clip(extracted, 0, 255).astype(np.uint8))
