"""
CSST106 · Laboratory Exercise No. 7 — Segmentation Techniques

Standalone activity source (offline / not wired to web yet).
Covers the lab procedure:
  1) Thresholding — Otsu + adaptive
  2) Region-based — region growing + watershed
  3) Edge-based — Canny + closed contours
  4) Semantic — pretrained DeepLabV3 (torchvision)

Run from project root:

    python sourcecode/lab07_segmentation/lab07_segmentation.py
"""

from __future__ import annotations

import time
from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np
import requests
import torch
from skimage.color import label2rgb
from skimage.segmentation import watershed
from torchvision.models.segmentation import DeepLabV3_ResNet50_Weights, deeplabv3_resnet50

LAB_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = LAB_DIR / "outputs"
SAMPLES_DIR = LAB_DIR / "samples"


def ensure_dirs() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    SAMPLES_DIR.mkdir(parents=True, exist_ok=True)


def download_file(url: str, dest: Path) -> Path:
    if dest.is_file() and dest.stat().st_size > 1000:
        return dest
    print(f"Downloading {dest.name} ...")
    resp = requests.get(url, timeout=120)
    resp.raise_for_status()
    dest.write_bytes(resp.content)
    return dest


def make_synthetic_samples() -> list[Path]:
    """Simple high-contrast + coins-like images for classical methods."""
    paths = []

    # Clear foreground blob (good for thresholding)
    simple = np.full((360, 480), 40, dtype=np.uint8)
    cv2.ellipse(simple, (180, 180), (90, 120), 0, 0, 360, 210, -1)
    cv2.circle(simple, (340, 140), 55, 190, -1)
    p = SAMPLES_DIR / "01_simple_gray.png"
    cv2.imwrite(str(p), simple)
    paths.append(p)

    # Non-uniform illumination for adaptive threshold
    uneven = simple.astype(np.float32)
    ramp = np.linspace(0, 90, uneven.shape[1], dtype=np.float32)
    uneven = np.clip(uneven + ramp, 0, 255).astype(np.uint8)
    p = SAMPLES_DIR / "02_uneven_illumination.png"
    cv2.imwrite(str(p), uneven)
    paths.append(p)

    # Touching circles for watershed
    coins = np.zeros((360, 480), dtype=np.uint8)
    centers = [(140, 160), (210, 160), (175, 220), (320, 180), (360, 220)]
    for c in centers:
        cv2.circle(coins, c, 45, 200, -1)
    coins = cv2.GaussianBlur(coins, (5, 5), 0)
    noise = np.random.default_rng(0).integers(0, 15, coins.shape, dtype=np.uint8)
    coins = cv2.add(coins, noise)
    p = SAMPLES_DIR / "03_touching_objects.png"
    cv2.imwrite(str(p), coins)
    paths.append(p)

    return paths


def fetch_natural_scene() -> Path:
    dest = SAMPLES_DIR / "04_natural_scene.jpg"
    urls = (
        "https://ultralytics.com/images/bus.jpg",
        "https://picsum.photos/seed/seg07/640/480.jpg",
    )
    for url in urls:
        try:
            return download_file(url, dest)
        except Exception as exc:  # noqa: BLE001
            print(f"Natural scene download failed ({exc})")
    # Fallback: colorize synthetic
    gray = cv2.imread(str(SAMPLES_DIR / "01_simple_gray.png"), cv2.IMREAD_GRAYSCALE)
    color = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
    cv2.imwrite(str(dest), color)
    return dest


def save_panel(path: Path, images: list[tuple[str, np.ndarray]], cmap=None) -> None:
    n = len(images)
    fig, axes = plt.subplots(1, n, figsize=(3.2 * n, 3.2))
    if n == 1:
        axes = [axes]
    for ax, (title, img) in zip(axes, images):
        if img.ndim == 2:
            ax.imshow(img, cmap=cmap or "gray")
        else:
            # OpenCV BGR -> RGB if looks like BGR uint8
            show = img
            if img.dtype == np.uint8 and img.shape[2] == 3:
                show = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            ax.imshow(show)
        ax.set_title(title, fontsize=10)
        ax.axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=130, bbox_inches="tight")
    plt.close(fig)


def part1_thresholding(simple: Path, uneven: Path) -> None:
    print("\n=== Part 1 · Thresholding ===")
    g = cv2.imread(str(simple), cv2.IMREAD_GRAYSCALE)
    u = cv2.imread(str(uneven), cv2.IMREAD_GRAYSCALE)

    _, otsu = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    adaptive = cv2.adaptiveThreshold(
        u, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 35, 5
    )
    _, otsu_on_uneven = cv2.threshold(u, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    save_panel(
        OUTPUT_DIR / "01_thresholding_otsu.png",
        [("Original", g), ("Otsu", otsu)],
    )
    save_panel(
        OUTPUT_DIR / "02_thresholding_adaptive.png",
        [
            ("Uneven illumination", u),
            ("Global Otsu (struggles)", otsu_on_uneven),
            ("Adaptive threshold", adaptive),
        ],
    )
    print("  Saved Otsu + adaptive results")


def region_growing(gray: np.ndarray, seeds: list[tuple[int, int]], tol: int = 20) -> np.ndarray:
    """Simple 4-connected region growing from seed points."""
    h, w = gray.shape
    mask = np.zeros((h, w), dtype=np.uint8)
    visited = np.zeros((h, w), dtype=bool)
    for label, (sy, sx) in enumerate(seeds, start=1):
        if not (0 <= sy < h and 0 <= sx < w):
            continue
        seed_val = int(gray[sy, sx])
        stack = [(sy, sx)]
        visited_local = set()
        while stack:
            y, x = stack.pop()
            if (y, x) in visited_local:
                continue
            if not (0 <= y < h and 0 <= x < w):
                continue
            if visited[y, x]:
                continue
            if abs(int(gray[y, x]) - seed_val) > tol:
                continue
            visited[y, x] = True
            visited_local.add((y, x))
            mask[y, x] = label * 40
            stack.extend([(y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)])
    return mask


def part2_region_based(coins_path: Path) -> None:
    print("\n=== Part 2 · Region-based (growing + watershed) ===")
    gray = cv2.imread(str(coins_path), cv2.IMREAD_GRAYSCALE)
    grown = region_growing(gray, seeds=[(160, 140), (160, 210), (180, 320)], tol=25)
    grown_color = cv2.applyColorMap((grown * 4).clip(0, 255).astype(np.uint8), cv2.COLORMAP_TURBO)

    # Watershed on touching objects
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    _, binary = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    kernel = np.ones((3, 3), np.uint8)
    opening = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel, iterations=2)
    sure_bg = cv2.dilate(opening, kernel, iterations=3)
    dist = cv2.distanceTransform(opening, cv2.DIST_L2, 5)
    _, sure_fg = cv2.threshold(dist, 0.45 * dist.max(), 255, 0)
    sure_fg = np.uint8(sure_fg)
    unknown = cv2.subtract(sure_bg, sure_fg)
    _, markers = cv2.connectedComponents(sure_fg)
    markers = markers + 1
    markers[unknown == 255] = 0
    color = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
    ws_markers = watershed(-dist, markers, mask=opening.astype(bool))
    ws_rgb = (label2rgb(ws_markers, image=gray, bg_label=0) * 255).astype(np.uint8)
    ws_bgr = cv2.cvtColor(ws_rgb, cv2.COLOR_RGB2BGR)

    # Also OpenCV watershed for comparison outline
    markers_cv = markers.copy()
    cv2.watershed(color, markers_cv)
    outline = color.copy()
    outline[markers_cv == -1] = [0, 0, 255]

    save_panel(
        OUTPUT_DIR / "03_region_growing.png",
        [("Original", gray), ("Region growing", grown_color)],
    )
    save_panel(
        OUTPUT_DIR / "04_watershed.png",
        [
            ("Original", gray),
            ("Distance transform", dist.astype(np.uint8)),
            ("Watershed regions", ws_bgr),
            ("Boundaries", outline),
        ],
    )
    print("  Saved region growing + watershed")


def part3_edge_based(simple: Path, coins: Path) -> None:
    print("\n=== Part 3 · Edge-based (Canny + contours) ===")
    for tag, path in (("simple", simple), ("coins", coins)):
        gray = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
        edges = cv2.Canny(gray, 80, 160)
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        canvas = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
        # Keep reasonably sized closed-ish contours
        kept = [c for c in contours if cv2.contourArea(c) > 80]
        cv2.drawContours(canvas, kept, -1, (0, 255, 0), 2)
        save_panel(
            OUTPUT_DIR / f"05_edge_{tag}.png",
            [("Original", gray), ("Canny edges", edges), ("Contour segmentation", canvas)],
        )
    print("  Saved Canny + contour results")


PASCAL_VOC_COLORS = np.array(
    [
        [0, 0, 0],
        [128, 0, 0],
        [0, 128, 0],
        [128, 128, 0],
        [0, 0, 128],
        [128, 0, 128],
        [0, 128, 128],
        [128, 128, 128],
        [64, 0, 0],
        [192, 0, 0],
        [64, 128, 0],
        [192, 128, 0],
        [64, 0, 128],
        [192, 0, 128],
        [64, 128, 128],
        [192, 128, 128],
        [0, 64, 0],
        [128, 64, 0],
        [0, 192, 0],
        [128, 192, 0],
        [0, 64, 128],
    ],
    dtype=np.uint8,
)


def decode_segmap(mask: np.ndarray) -> np.ndarray:
    h, w = mask.shape
    rgb = np.zeros((h, w, 3), dtype=np.uint8)
    for cls_id in np.unique(mask):
        if cls_id >= len(PASCAL_VOC_COLORS):
            continue
        rgb[mask == cls_id] = PASCAL_VOC_COLORS[cls_id]
    return rgb


def part4_semantic(scene_path: Path) -> None:
    print("\n=== Part 4 · Semantic segmentation (DeepLabV3-ResNet50) ===")
    weights = DeepLabV3_ResNet50_Weights.DEFAULT
    model = deeplabv3_resnet50(weights=weights)
    model.eval()
    preprocess = weights.transforms()

    bgr = cv2.imread(str(scene_path))
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    from PIL import Image

    pil = Image.fromarray(rgb)
    inp = preprocess(pil).unsqueeze(0)
    t0 = time.time()
    with torch.inference_mode():
        out = model(inp)["out"][0]
    elapsed = time.time() - t0
    pred = out.argmax(0).cpu().numpy().astype(np.uint8)

    # Resize mask to original image size
    pred_resized = cv2.resize(pred, (bgr.shape[1], bgr.shape[0]), interpolation=cv2.INTER_NEAREST)
    color_mask = decode_segmap(pred_resized)
    overlay = cv2.addWeighted(bgr, 0.55, cv2.cvtColor(color_mask, cv2.COLOR_RGB2BGR), 0.45, 0)

    save_panel(
        OUTPUT_DIR / "06_semantic_deeplab.png",
        [
            ("Input scene", bgr),
            ("Semantic mask", cv2.cvtColor(color_mask, cv2.COLOR_RGB2BGR)),
            ("Overlay", overlay),
        ],
    )
    classes = sorted({int(c) for c in np.unique(pred_resized) if c > 0})
    names = weights.meta.get("categories", [])
    labeled = []
    for c in classes:
        name = names[c] if c < len(names) else str(c)
        labeled.append(f"{c}:{name}")
    (OUTPUT_DIR / "07_semantic_classes.txt").write_text(
        f"inference_seconds={elapsed:.2f}\nclasses={', '.join(labeled)}\n",
        encoding="utf-8",
    )
    print(f"  DeepLab done in {elapsed:.2f}s · classes: {labeled}")


def write_summary() -> None:
    text = (
        "methods=otsu,adaptive_threshold,region_growing,watershed,canny_contours,deeplabv3_resnet50\n"
        "note=Library DOCX normalized to Exercise No. 7 / Segmentation spelling\n"
        "semantic_model=torchvision deeplabv3_resnet50 (COCO/VOC pretrained)\n"
    )
    (OUTPUT_DIR / "08_run_summary.txt").write_text(text, encoding="utf-8")


def main() -> None:
    print("=== Lab 07 · Segmentation Techniques ===")
    ensure_dirs()
    simple, uneven, coins = make_synthetic_samples()
    scene = fetch_natural_scene()
    part1_thresholding(simple, uneven)
    part2_region_based(coins)
    part3_edge_based(simple, coins)
    part4_semantic(scene)
    write_summary()
    print(f"\nOutputs saved under {OUTPUT_DIR}")
    print("Web UI is NOT wired yet — completed DOCX will be staged under ready/.")


if __name__ == "__main__":
    main()
