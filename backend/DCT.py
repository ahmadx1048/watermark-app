import numpy as np
import cv2
from scipy.fftpack import dct, idct


def embed_watermark(image_path, watermark_path, output_path, alpha=0.03):
    image     = cv2.imread(image_path,     cv2.IMREAD_GRAYSCALE)
    watermark = cv2.imread(watermark_path, cv2.IMREAD_GRAYSCALE)

    watermark = cv2.resize(watermark, (image.shape[1], image.shape[0]))

    image_dct     = dct(dct(image.T,     norm='ortho').T, norm='ortho')
    watermark_dct = dct(dct(watermark.T, norm='ortho').T, norm='ortho')

    height, width = image_dct.shape
    watermark_dct = cv2.resize(watermark_dct, (width, height))
    watermark_dct = np.pad(
        watermark_dct,
        ((0, height - watermark_dct.shape[0]),
         (0, width  - watermark_dct.shape[1])),
        mode='constant', constant_values=0
    )

    watermarked_dct   = image_dct + alpha * watermark_dct
    watermarked_image = idct(idct(watermarked_dct.T, norm='ortho').T, norm='ortho')
    watermarked_image = np.clip(watermarked_image, 0, 255).astype(np.uint8)

    cv2.imwrite(output_path, watermarked_image)


def extract_watermark(original_image_path, watermarked_image_path,
                      output_path, watermark_size=None, alpha=0.03):
    original_image    = cv2.imread(original_image_path,    cv2.IMREAD_GRAYSCALE)
    watermarked_image = cv2.imread(watermarked_image_path, cv2.IMREAD_GRAYSCALE)

    # Ensure both images have identical dimensions before subtraction
    if original_image.shape != watermarked_image.shape:
        h, w = original_image.shape
        watermarked_image = cv2.resize(watermarked_image, (w, h),
                                       interpolation=cv2.INTER_LINEAR)

    original_dct    = dct(dct(original_image.T,    norm='ortho').T, norm='ortho')
    watermarked_dct = dct(dct(watermarked_image.T, norm='ortho').T, norm='ortho')

    watermark_dct = (watermarked_dct - original_dct) / alpha
    watermark     = idct(idct(watermark_dct.T, norm='ortho').T, norm='ortho')

    # Use the original image size as default output size instead of a hardcoded value
    if watermark_size is None:
        watermark_size = (original_image.shape[1], original_image.shape[0])
    watermark = cv2.resize(watermark, watermark_size, interpolation=cv2.INTER_LINEAR)
    watermark = cv2.normalize(watermark, None, 0, 255, cv2.NORM_MINMAX)
    watermark = watermark.astype(np.uint8)

    cv2.imwrite(output_path, watermark)


# ── Guard: prevents auto-execution on import ─────────────────────────────────
if __name__ == "__main__":
    embed_watermark('breast_cancer_image.jpg', 'watermark.png', 'watermarked_image.jpg')
    extract_watermark('breast_cancer_image.jpg', 'watermarked_image.jpg',
                      'extracted_watermark.png')
