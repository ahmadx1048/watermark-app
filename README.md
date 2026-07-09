# Medical Image Watermarking — Desktop Application

> **End of Year Project (PFA)** · Polytech Monastir · Academic Year 2025–2026  
> Student: Ahmed Zghidi Megdiche · Supervisor: Dr. Ayoub Mhaouch

A desktop application for embedding and extracting invisible digital watermarks in medical images, built with Python and PyQt6. Implements four watermarking algorithms — LSB, DCT, DFT, and DWT — through a modern Fluent Design interface.

---

## What it does

Medical images (X-rays, MRIs, CT scans) are often stored and transmitted separately from their diagnostic reports, making them vulnerable to tampering, misidentification, and fraud. This application addresses that by embedding patient or ownership information invisibly into the image itself, making it self-authenticating.

**Embed:** Supply a host medical image and a watermark image. Select an algorithm. The app produces a visually identical watermarked copy.

**Extract:** Supply a watermarked image (and the original, for frequency-domain algorithms). The app recovers the hidden watermark.

---

## Screenshots

<img width="1919" height="1020" alt="Screenshot 2026-06-02 153426" src="https://github.com/user-attachments/assets/ad94a92f-249f-49d8-b82c-e98e666ef38b" />
<img width="1919" height="1019" alt="Screenshot 2026-06-02 153341" src="https://github.com/user-attachments/assets/2c1f6fb6-3bf2-4284-8bf3-2d3540183c56" />


---

## Algorithms

| Algorithm | Domain | Blind extraction | Default α | Library |
|-----------|--------|-----------------|-----------|---------|
| LSB | Spatial | ✅ Yes | — | OpenCV |
| DCT | Frequency | ❌ No | 0.03 | SciPy |
| DFT | Frequency | ❌ No | 0.05 | NumPy |
| DWT | Frequency | ❌ No | 0.01 | PyWavelets |

**Blind** means extraction does not require the original image. LSB reads watermark bits directly from pixel LSBs. DCT, DFT, and DWT recover the watermark by subtracting the original's transform coefficients from the watermarked image's.

---

## Architecture

```
main.py                        ← Entry point (QApplication must be first)
ui/
├── main_window.py             ← FluentWindow shell + sidebar navigation
├── embed_page.py              ← Insert Watermark page
├── extract_page.py            ← Extract Watermark page
└── worker.py                  ← QThread workers (keeps UI responsive)
backend/
├── watermark_api.py           ← Unified embed() / extract() interface
├── DCT.py
├── DFT.py
├── DWT.py
└── LSB.py
output/                        ← Auto-created, holds all results
```

The app follows a four-layer architecture:

```
Presentation  →  ui/ pages
Concurrency   →  QThread workers
Service       →  watermark_api.py
Algorithms    →  DCT / DFT / DWT / LSB modules
```

---

## Tech stack

- **Language:** Python 3.11
- **GUI:** PyQt6 + PyQt-Fluent-Widgets (Fluent Design)
- **Image processing:** OpenCV, NumPy
- **DCT:** SciPy (`scipy.fftpack`)
- **DWT:** PyWavelets (`pywt`)
- **DFT:** NumPy (`numpy.fft`)

---

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/your-username/medical-watermarking.git
cd medical-watermarking
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
python main.py
```

---

## Usage

### Embedding a watermark

1. Open the **Insert Watermark** page from the sidebar.
2. Click **Browse File** under *Host Image* and select your medical image.
3. Click **Browse File** under *Watermark Image* and select the image to hide.
4. Select an algorithm using the radio buttons.
5. Click **Embed Watermark**.
6. When processing completes, the result appears in the preview. Click **Save Result Image** to export it.

### Extracting a watermark

1. Open the **Extract Watermark** page from the sidebar.
2. Click **Browse Watermarked Image** and select the watermarked image.
3. If using DCT, DFT, or DWT — also browse for the **Original Image**. (This field is hidden automatically for LSB.)
4. Select the same algorithm used during embedding.
5. Click **Extract Watermark**.
6. The recovered watermark appears in the preview. Click **Save** to export it.

---

## Requirements

```
PyQt6
PyQt-Fluent-Widgets[full]
Pillow
numpy
opencv-python
scipy
PyWavelets
```

---

## Project structure notes

- `watermark_api.py` is the adapter layer that normalizes the inconsistent interfaces across the four algorithm modules (DCT takes file paths; DFT/DWT/LSB take NumPy arrays).
- All heavy computation runs in `QThread` workers to keep the UI responsive.
- Extracted watermarks are min-max normalized before saving to fix brightness issues caused by dividing by small alpha values.
- DFT extraction additionally applies CLAHE equalization to reduce the ghost of the original image that appears due to quantization noise.

---

## License

This project was developed as an academic end-of-year project (PFA) at Polytech Monastir. All rights reserved.
