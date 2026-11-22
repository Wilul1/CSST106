"""
CSST106 · Laboratory Exercise No. 3 — Histogram Equalization & Contrast Adjustment

Standalone OpenCV activity source for VisionLab.
Run from the project root:

    python sourcecode/lab03_histogram/lab03_histogram.py
"""

from __future__ import annotations

from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np

LAB_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = LAB_DIR / "outputs"
PROJECT_ROOT = LAB_DIR.parents[1]
DEMO_IMAGE = PROJECT_ROOT / "assets" / "samples" / "lab03_histogram_demo.png"


def ensure_demo_image() -> Path:
    """Low-contrast sample so equalization changes are easy to see."""
    DEMO_IMAGE.parent.mkdir(parents=True, exist_ok=True)
    if DEMO_IMAGE.is_file():
        return DEMO_IMAGE

    img = np.full((280, 360), 90, dtype=np.uint8)
    cv2.rectangle(img, (40, 40), (150, 140), 120, -1)
    cv2.circle(img, (250, 100), 50, 70, -1)
    cv2.putText(img, "LOW CONTRAST", (70, 210), cv2.FONT_HERSHEY_SIMPLEX, 0.7, 110, 2)
    # Mild noise so CLAHE vs global equalization differ
    noise = np.random.default_rng(0).integers(-8, 9, img.shape, dtype=np.int16)
    img = np.clip(img.astype(np.int16) + noise, 0, 255).astype(np.uint8)
    cv2.imwrite(str(DEMO_IMAGE), img)
    return DEMO_IMAGE


def save(name: str, image: np.ndarray) -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUTPUT_DIR / name
    cv2.imwrite(str(path), image)
    return path


def plot_histograms(
    images: dict[str, np.ndarray],
    out_name: str,
) -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    n = len(images)
    fig, axes = plt.subplots(1, n, figsize=(4 * n, 3))
    if n == 1:
        axes = [axes]
    for ax, (title, img) in zip(axes, images.items()):
        ax.hist(img.ravel(), bins=256, range=(0, 256), color="steelblue")
        ax.set_title(title)
        ax.set_xlim(0, 255)
        ax.set_xlabel("Intensity")
        ax.set_ylabel("Count")
    fig.tight_layout()
    path = OUTPUT_DIR / out_name
    fig.savefig(path, dpi=120)
    plt.close(fig)
    return path


def contrast_stretch(gray: np.ndarray) -> np.ndarray:
    """Simple linear contrast stretch to full 0–255 range."""
    lo, hi = int(gray.min()), int(gray.max())
    if hi <= lo:
        return gray.copy()
    stretched = (gray.astype(np.float32) - lo) * (255.0 / (hi - lo))
    return np.clip(stretched, 0, 255).astype(np.uint8)


def main() -> None:
    print("=== Lab 03 · Histogram Equalization & Contrast Adjustment ===")

    source = ensure_demo_image()
    gray = cv2.imread(str(source), cv2.IMREAD_GRAYSCALE)
    if gray is None:
        raise SystemExit(f"Failed to load: {source}")
    print(f"Loaded: {source}  shape={gray.shape}")

    equalized = cv2.equalizeHist(gray)
    stretched = contrast_stretch(gray)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    clahe_img = clahe.apply(gray)

    save("01_original_gray.png", gray)
    save("02_equalizeHist.png", equalized)
    save("03_contrast_stretch.png", stretched)
    save("04_CLAHE.png", clahe_img)

    # Comparison strip
    h, w = gray.shape
    panel = np.zeros((h, w * 4), dtype=np.uint8)
    panel[:, 0:w] = gray
    panel[:, w : 2 * w] = equalized
    panel[:, 2 * w : 3 * w] = stretched
    panel[:, 3 * w : 4 * w] = clahe_img
    save("05_comparison_orig_eq_stretch_clahe.png", panel)

    plot_histograms(
        {
            "Original": gray,
            "equalizeHist": equalized,
            "Contrast stretch": stretched,
            "CLAHE": clahe_img,
        },
        "06_histograms.png",
    )

    print("Saved images + histogram plots to:", OUTPUT_DIR)
    print(
        "Notes: equalizeHist spreads intensities globally; "
        "CLAHE does it tile-by-tile so local details stay clearer."
    )


if __name__ == "__main__":
    main()
