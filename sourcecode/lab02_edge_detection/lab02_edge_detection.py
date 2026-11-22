"""
CSST106 · Laboratory Exercise — Edge Detection (Sobel + Canny)

Standalone OpenCV activity source for VisionLab.
Run from the project root:

    python sourcecode/lab02_edge_detection/lab02_edge_detection.py
"""

from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np

LAB_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = LAB_DIR / "outputs"
PROJECT_ROOT = LAB_DIR.parents[1]
DEMO_IMAGE = PROJECT_ROOT / "assets" / "samples" / "lab02_edge_demo.png"


def ensure_demo_image() -> Path:
    """Create a sample with clear geometric edges if missing."""
    DEMO_IMAGE.parent.mkdir(parents=True, exist_ok=True)
    if DEMO_IMAGE.is_file():
        return DEMO_IMAGE

    img = np.full((320, 420, 3), 235, dtype=np.uint8)
    cv2.rectangle(img, (40, 40), (180, 160), (40, 40, 200), -1)
    cv2.circle(img, (300, 110), 55, (40, 160, 40), -1)
    cv2.line(img, (30, 250), (390, 250), (20, 20, 20), 4)
    pts = np.array([[120, 200], [200, 290], [40, 290]], np.int32)
    cv2.fillPoly(img, [pts], (200, 80, 40))
    cv2.putText(
        img,
        "VisionLab Lab 2",
        (110, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (30, 30, 30),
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


def run_edge_detection(
    image_path: Path,
    *,
    canny_low: int = 100,
    canny_high: int = 200,
    blur_ksize: int = 3,
) -> dict[str, np.ndarray]:
    """Perform Sobel and Canny edge detection on a grayscale-loaded image."""
    gray = cv2.imread(str(image_path), cv2.IMREAD_GRAYSCALE)
    if gray is None:
        raise FileNotFoundError(f"Image not found or unreadable: {image_path}")

    k = blur_ksize if blur_ksize % 2 == 1 else blur_ksize + 1
    blurred = cv2.GaussianBlur(gray, (k, k), 0)

    sobelx = cv2.Sobel(blurred, cv2.CV_64F, 1, 0, ksize=3)
    sobely = cv2.Sobel(blurred, cv2.CV_64F, 0, 1, ksize=3)
    sobel = cv2.magnitude(sobelx, sobely)
    sobel_u8 = cv2.normalize(sobel, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)

    canny = cv2.Canny(blurred, canny_low, canny_high)

    return {
        "gray": gray,
        "blurred": blurred,
        "sobel": sobel_u8,
        "canny": canny,
    }


def main() -> None:
    print("=== Lab 02 · Edge Detection (Sobel + Canny) ===")

    source = ensure_demo_image()
    print(f"Input: {source}")

    results = run_edge_detection(source, canny_low=100, canny_high=200)
    save("01_original_gray.png", results["gray"])
    save("02_gaussian_blur.png", results["blurred"])
    save("03_sobel_edges.png", results["sobel"])
    save("04_canny_edges.png", results["canny"])

    # Side-by-side comparison panel for the report
    h = results["gray"].shape[0]
    w = results["gray"].shape[1]
    panel = np.zeros((h, w * 3), dtype=np.uint8)
    panel[:, 0:w] = results["gray"]
    panel[:, w : 2 * w] = results["sobel"]
    panel[:, 2 * w : 3 * w] = results["canny"]
    save("05_comparison_original_sobel_canny.png", panel)

    print("Sobel: gradient magnitude edges (thicker / continuous responses).")
    print("Canny: hysteresis-thresholded edges (thinner / cleaner contours).")
    print(f"Done. Outputs saved to: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
