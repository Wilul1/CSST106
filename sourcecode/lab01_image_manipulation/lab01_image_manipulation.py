"""
CSST106 · Laboratory Exercise No. 1 — Image Manipulation

Standalone OpenCV activity source for VisionLab.
Run from the project root:

    python sourcecode/lab01_image_manipulation/lab01_image_manipulation.py
"""

from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np

LAB_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = LAB_DIR / "outputs"
PROJECT_ROOT = LAB_DIR.parents[1]
DEMO_IMAGE = PROJECT_ROOT / "assets" / "samples" / "lab01_demo_bgr.png"


def ensure_demo_image() -> Path:
    """Create a simple BGR demo image if one is not already available."""
    DEMO_IMAGE.parent.mkdir(parents=True, exist_ok=True)
    if DEMO_IMAGE.is_file():
        return DEMO_IMAGE

    img = np.zeros((240, 320, 3), dtype=np.uint8)
    cv2.rectangle(img, (20, 20), (140, 120), (255, 0, 0), -1)  # Blue
    cv2.rectangle(img, (160, 20), (300, 120), (0, 255, 0), -1)  # Green
    cv2.rectangle(img, (20, 140), (140, 220), (0, 0, 255), -1)  # Red
    cv2.rectangle(img, (160, 140), (300, 220), (0, 255, 255), -1)  # Yellow
    cv2.putText(
        img,
        "VisionLab Lab 1",
        (55, 128),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.75,
        (255, 255, 255),
        2,
        cv2.LINE_AA,
    )
    cv2.imwrite(str(DEMO_IMAGE), img)
    return DEMO_IMAGE


def save(name: str, image: np.ndarray) -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUTPUT_DIR / name
    cv2.imwrite(str(path), image)
    return path


def main() -> None:
    print("=== Lab 01 · Image Manipulation ===")

    # Part 1 — Load and explore
    source = ensure_demo_image()
    image = cv2.imread(str(source), cv2.IMREAD_COLOR)
    if image is None:
        raise SystemExit(f"Failed to load image: {source}")

    height, width, channels = image.shape
    print(f"Loaded: {source}")
    print(f"Shape: {(height, width, channels)}  (H, W, C) — BGR OpenCV default")

    save("01_original.png", image)

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    print(f"Grayscale shape: {gray.shape}")
    save("02_grayscale.png", gray)

    # Pixel inspect / edit
    x, y = 40, 40
    before = image[y, x].copy()
    print(f"Pixel (x={x}, y={y}) before BGR: {before.tolist()}")
    edited = image.copy()
    edited[y, x] = (0, 255, 255)  # Yellow in BGR
    after = edited[y, x]
    print(f"Pixel (x={x}, y={y}) after  BGR: {after.tolist()}")
    save("03_pixel_edit.png", edited)

    # Part 2 — Basic operations
    cropped = image[20:110, 20:150].copy()
    print(f"Cropped ROI shape: {cropped.shape}")
    save("04_cropped.png", cropped)

    resized = cv2.resize(image, (160, 120), interpolation=cv2.INTER_AREA)
    print(f"Resized shape: {resized.shape}")
    save("05_resized.png", resized)

    rotated = cv2.rotate(image, cv2.ROTATE_90_CLOCKWISE)
    print(f"Rotated 90° CW shape: {rotated.shape}")
    save("06_rotated.png", rotated)

    print(f"Done. Outputs saved to: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
