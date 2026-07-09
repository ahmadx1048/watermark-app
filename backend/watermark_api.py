import cv2
import numpy as np
import os
import time

# Algorithms that need the ORIGINAL image to extract (all except LSB)
NEEDS_ORIGINAL_FOR_EXTRACT = {"DCT", "DFT", "DWT"}


def embed(algorithm: str, host_path: str, watermark_path: str,
          output_path: str, alpha: float = None) -> str:
    start_time = time.perf_counter()

    """
    Embed a watermark into a host image using the specified algorithm.

    Parameters:
        algorithm   : one of "DCT", "DFT", "DWT", "LSB"
        host_path   : path to the original medical image
        watermark_path : path to the watermark image
        output_path : where to save the watermarked result
        alpha       : embedding strength (uses per-algo default if None)

    Returns:
        output_path on success
    """
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

    if algorithm == "DCT":
        from backend.DCT import embed_watermark
        embed_watermark(host_path, watermark_path, output_path,
                        alpha=alpha if alpha else 0.03)

    elif algorithm == "DFT":
        from backend.DFT import embed_watermark
        image    = cv2.imread(host_path,      cv2.IMREAD_GRAYSCALE)
        watermark = cv2.imread(watermark_path, cv2.IMREAD_GRAYSCALE)
        result = embed_watermark(image, watermark, alpha=alpha if alpha else 0.01)
        result = np.clip(result, 0, 255).astype(np.uint8)
        cv2.imwrite(output_path, result)

    elif algorithm == "DWT":
        from backend.DWT import embed_watermark_dwt
        image    = cv2.imread(host_path,      cv2.IMREAD_GRAYSCALE)
        watermark = cv2.imread(watermark_path, cv2.IMREAD_GRAYSCALE)
        result = embed_watermark_dwt(image, watermark, alpha=alpha if alpha else 0.01)
        result = np.clip(result, 0, 255).astype(np.uint8)
        cv2.imwrite(output_path, result)

    elif algorithm == "LSB":
        from backend.LSB import embed_watermark_lsb
        image    = cv2.imread(host_path,      cv2.IMREAD_GRAYSCALE)
        watermark = cv2.imread(watermark_path, cv2.IMREAD_GRAYSCALE)
        result = embed_watermark_lsb(image, watermark)
        cv2.imwrite(output_path, result)

    else:
        raise ValueError(f"Unknown algorithm: {algorithm}")
    execution_time = (time.perf_counter() - start_time)
    return output_path, execution_time


def extract(algorithm: str, watermarked_path: str,
            original_path: str = None, output_dir: str = "output",
            alpha: float = None) -> str:
    start_time = time.perf_counter()
    """
    Extract the hidden watermark from a watermarked image.

    Parameters:
        algorithm       : one of "DCT", "DFT", "DWT", "LSB"
        watermarked_path: path to the watermarked image
        original_path   : path to the original image (NOT needed for LSB)
        output_dir      : folder where extracted watermark is saved
        alpha           : must match the alpha used during embedding

    Returns:
        path to the extracted watermark image
    """
    os.makedirs(output_dir, exist_ok=True)
    extracted_path = os.path.join(output_dir, "extracted_watermark.png")

    if algorithm == "DCT":
        from backend.DCT import extract_watermark
        extract_watermark(original_path, watermarked_path,
                          extracted_path, alpha=alpha if alpha else 0.03)

    elif algorithm == "DFT":
        from backend.DFT import extract_watermark
        watermarked = cv2.imread(watermarked_path, cv2.IMREAD_GRAYSCALE)
        original    = cv2.imread(original_path,    cv2.IMREAD_GRAYSCALE)
        result = extract_watermark(watermarked, original,
                                   alpha=alpha if alpha else 0.01)
        result = np.clip(result, 0, 255).astype(np.uint8)
        cv2.imwrite(extracted_path, result)

    elif algorithm == "DWT":
        from backend.DWT import extract_watermark_dwt
        watermarked = cv2.imread(watermarked_path, cv2.IMREAD_GRAYSCALE)
        original    = cv2.imread(original_path,    cv2.IMREAD_GRAYSCALE)
        result = extract_watermark_dwt(watermarked, original,
                                       alpha=alpha if alpha else 0.01)
        cv2.imwrite(extracted_path, result)

    elif algorithm == "LSB":
        from backend.LSB import extract_watermark_lsb
        watermarked = cv2.imread(watermarked_path, cv2.IMREAD_GRAYSCALE)
        result = extract_watermark_lsb(watermarked)
        cv2.imwrite(extracted_path, result)

    else:
        raise ValueError(f"Unknown algorithm: {algorithm}")
    execution_time = (time.perf_counter() - start_time)
    return extracted_path, execution_time
