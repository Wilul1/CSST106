"""
CSST106 · Laboratory Exercise No. 4 — SURF / Feature Detection

Standalone OpenCV activity source for VisionLab.

Note: classic SURF is patented and disabled in many OpenCV builds
(`OPENCV_ENABLE_NONFREE`). This script follows the lab guide's fallback:
run SIFT + ORB, do feature matching, and discuss SURF conceptually.

Run from the project root:

    python sourcecode/lab04_surf/lab04_surf.py
"""

from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np

LAB_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = LAB_DIR / "outputs"
PROJECT_ROOT = LAB_DIR.parents[1]
DEMO_A = PROJECT_ROOT / "assets" / "samples" / "lab04_surf_a.png"
DEMO_B = PROJECT_ROOT / "assets" / "samples" / "lab04_surf_b.png"


def ensure_demo_images() -> tuple[Path, Path]:
    """Two related images so matching has something real to work with."""
    DEMO_A.parent.mkdir(parents=True, exist_ok=True)
    if not DEMO_A.is_file():
        img = np.full((300, 400, 3), 240, dtype=np.uint8)
        cv2.rectangle(img, (60, 50), (180, 170), (40, 40, 180), -1)
        cv2.circle(img, (280, 110), 45, (40, 150, 40), -1)
        cv2.putText(img, "VisionLab A", (110, 250), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (20, 20, 20), 2)
        cv2.imwrite(str(DEMO_A), img)

    if not DEMO_B.is_file():
        base = cv2.imread(str(DEMO_A))
        # Slightly rotated / shifted version of A for matching.
        h, w = base.shape[:2]
        M = cv2.getRotationMatrix2D((w / 2, h / 2), 15, 0.9)
        M[0, 2] += 20
        M[1, 2] += 10
        warped = cv2.warpAffine(base, M, (w, h), borderValue=(240, 240, 240))
        cv2.putText(warped, "VisionLab B", (110, 250), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (20, 20, 20), 2)
        cv2.imwrite(str(DEMO_B), warped)

    return DEMO_A, DEMO_B


def save(name: str, image: np.ndarray) -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUTPUT_DIR / name
    cv2.imwrite(str(path), image)
    return path


def try_create_surf(hessian_threshold: int = 400):
    """Return a SURF detector if this OpenCV build allows it."""
    if not hasattr(cv2, "xfeatures2d"):
        return None, "xfeatures2d module not available"
    try:
        surf = cv2.xfeatures2d.SURF_create(hessianThreshold=hessian_threshold)
        return surf, None
    except Exception as exc:  # noqa: BLE001
        return None, str(exc)


def detect_draw(gray: np.ndarray, detector, color=(0, 0, 255)) -> tuple[np.ndarray, int]:
    keypoints, descriptors = detector.detectAndCompute(gray, None)
    drawn = cv2.drawKeypoints(
        gray,
        keypoints,
        None,
        color,
        cv2.DRAW_MATCHES_FLAGS_DRAW_RICH_KEYPOINTS,
    )
    return drawn, len(keypoints or [])


def match_features(gray_a: np.ndarray, gray_b: np.ndarray) -> tuple[np.ndarray, int]:
    """Match two images with ORB + BFMatcher (Hamming)."""
    orb = cv2.ORB_create(nfeatures=800)
    kp1, des1 = orb.detectAndCompute(gray_a, None)
    kp2, des2 = orb.detectAndCompute(gray_b, None)
    if des1 is None or des2 is None:
        blank = np.hstack([gray_a, gray_b])
        return blank, 0

    bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
    matches = bf.match(des1, des2)
    matches = sorted(matches, key=lambda m: m.distance)
    top = matches[:40]
    out = cv2.drawMatches(
        gray_a,
        kp1,
        gray_b,
        kp2,
        top,
        None,
        flags=cv2.DrawMatchesFlags_NOT_DRAW_SINGLE_POINTS,
    )
    return out, len(top)


def main() -> None:
    print("=== Lab 04 · SURF / Feature Detection ===")
    path_a, path_b = ensure_demo_images()
    gray_a = cv2.imread(str(path_a), cv2.IMREAD_GRAYSCALE)
    gray_b = cv2.imread(str(path_b), cv2.IMREAD_GRAYSCALE)
    if gray_a is None or gray_b is None:
        raise SystemExit("Could not load demo images.")

    save("01_image_a.png", gray_a)
    save("02_image_b.png", gray_b)

    surf, surf_err = try_create_surf(400)
    if surf is not None:
        drawn, n = detect_draw(gray_a, surf, (255, 0, 0))
        save("03_surf_keypoints.png", drawn)
        print(f"SURF keypoints: {n}")
    else:
        print("SURF unavailable in this OpenCV build (expected if patented/nonfree).")
        print(f"  detail: {surf_err}")
        print("  Falling back to SIFT + ORB as stated in the lab notes.")

    # Hessian-threshold style exploration using SIFT contrastThreshold / ORB nfeatures
    sift_loose = cv2.SIFT_create(contrastThreshold=0.03)
    sift_strict = cv2.SIFT_create(contrastThreshold=0.10)
    d1, n1 = detect_draw(gray_a, sift_loose, (0, 255, 0))
    d2, n2 = detect_draw(gray_a, sift_strict, (0, 255, 0))
    save("04_sift_more_keypoints.png", d1)
    save("05_sift_fewer_keypoints.png", d2)
    print(f"SIFT keypoints (looser): {n1}")
    print(f"SIFT keypoints (stricter): {n2}")

    orb = cv2.ORB_create(nfeatures=500)
    d3, n3 = detect_draw(gray_a, orb, (255, 128, 0))
    save("06_orb_keypoints.png", d3)
    print(f"ORB keypoints: {n3}")

    # Upright-style: ORB without rotation awareness in matching sense —
    # we still draw ORB keypoints as the free upright-friendly detector.
    orb_up = cv2.ORB_create(nfeatures=500, scoreType=cv2.ORB_HARRIS_SCORE)
    d4, n4 = detect_draw(gray_a, orb_up, (0, 128, 255))
    save("07_upright_style_orb.png", d4)
    print(f"Upright-style ORB keypoints: {n4}")

    matched, n_match = match_features(gray_a, gray_b)
    save("08_feature_matching_orb.png", matched)
    print(f"ORB matches drawn (top): {n_match}")
    print(f"Outputs: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
