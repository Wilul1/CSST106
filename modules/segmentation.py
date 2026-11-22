"""
Lab Activity 7 — Segmentation Techniques (CSST106)

Classical OpenCV / scikit-image methods + optional DeepLabV3 semantic preview.
"""

from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np
import streamlit as st
from skimage.color import label2rgb
from skimage.segmentation import watershed

from modules.base import ExperimentSpec

SPEC = ExperimentSpec(
    module_id="segmentation",
    title="Image Segmentation",
    short_label="07 · Image Segmentation",
    description=(
        "Lab Activity 7: thresholding, region growing, watershed, edge-based "
        "contours, and DeepLabV3 semantic segmentation."
    ),
    topic="Segmentation techniques",
    status="implemented",
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
LAB_DIR = PROJECT_ROOT / "sourcecode" / "lab07_segmentation"
SAMPLES_DIR = LAB_DIR / "samples"
OUTPUTS_DIR = LAB_DIR / "outputs"
SOURCECODE_SCRIPT = LAB_DIR / "lab07_segmentation.py"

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


def _rgb(img: np.ndarray) -> np.ndarray:
    if img.ndim == 2:
        return img
    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)


def ensure_samples() -> None:
    SAMPLES_DIR.mkdir(parents=True, exist_ok=True)
    simple = SAMPLES_DIR / "01_simple_gray.png"
    if simple.is_file():
        return
    # Lightweight fallback if standalone script not run yet
    g = np.full((360, 480), 40, dtype=np.uint8)
    cv2.ellipse(g, (180, 180), (90, 120), 0, 0, 360, 210, -1)
    cv2.circle(g, (340, 140), 55, 190, -1)
    cv2.imwrite(str(simple), g)
    uneven = np.clip(g.astype(np.float32) + np.linspace(0, 90, g.shape[1]), 0, 255).astype(
        np.uint8
    )
    cv2.imwrite(str(SAMPLES_DIR / "02_uneven_illumination.png"), uneven)
    coins = np.zeros((360, 480), dtype=np.uint8)
    for c in ((140, 160), (210, 160), (175, 220), (320, 180), (360, 220)):
        cv2.circle(coins, c, 45, 200, -1)
    cv2.imwrite(str(SAMPLES_DIR / "03_touching_objects.png"), cv2.GaussianBlur(coins, (5, 5), 0))


def region_growing(gray: np.ndarray, seeds: list[tuple[int, int]], tol: int = 20) -> np.ndarray:
    h, w = gray.shape
    mask = np.zeros((h, w), dtype=np.uint8)
    visited = np.zeros((h, w), dtype=bool)
    for label, (sy, sx) in enumerate(seeds, start=1):
        if not (0 <= sy < h and 0 <= sx < w):
            continue
        seed_val = int(gray[sy, sx])
        stack = [(sy, sx)]
        while stack:
            y, x = stack.pop()
            if not (0 <= y < h and 0 <= x < w) or visited[y, x]:
                continue
            if abs(int(gray[y, x]) - seed_val) > tol:
                continue
            visited[y, x] = True
            mask[y, x] = label * 40
            stack.extend([(y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)])
    return mask


def run_watershed(gray: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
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
    ws = watershed(-dist, markers, mask=opening.astype(bool))
    ws_rgb = (label2rgb(ws, image=gray, bg_label=0) * 255).astype(np.uint8)
    color = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
    markers_cv = markers.copy()
    cv2.watershed(color, markers_cv)
    outline = color.copy()
    outline[markers_cv == -1] = [0, 0, 255]
    return cv2.cvtColor(ws_rgb, cv2.COLOR_RGB2BGR), outline


@st.cache_resource(show_spinner="Loading DeepLabV3…")
def load_deeplab():
    import torch
    from torchvision.models.segmentation import DeepLabV3_ResNet50_Weights, deeplabv3_resnet50

    weights = DeepLabV3_ResNet50_Weights.DEFAULT
    model = deeplabv3_resnet50(weights=weights)
    model.eval()
    return model, weights


def decode_segmap(mask: np.ndarray) -> np.ndarray:
    h, w = mask.shape
    rgb = np.zeros((h, w, 3), dtype=np.uint8)
    for cls_id in np.unique(mask):
        if 0 <= cls_id < len(PASCAL_VOC_COLORS):
            rgb[mask == cls_id] = PASCAL_VOC_COLORS[cls_id]
    return rgb


def render_results_preview() -> None:
    preview = OUTPUTS_DIR / "06_semantic_deeplab.png"
    if preview.is_file():
        st.caption("Segmentation preview (DeepLab overlay panel)")
        st.image(_rgb(cv2.imread(str(preview))), use_container_width=True)
    else:
        st.caption("Run the standalone Lab 7 script to generate preview outputs.")


def render() -> None:
    st.markdown(
        '<h2 class="vl-section-title">Laboratory Activity 7 — Segmentation Techniques</h2>',
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <p class="vl-section-sub">
          CSST106 · Computer Vision and Perception · Week 13<br/>
          Thresholding, region-based, edge-based, and semantic segmentation.
        </p>
        """,
        unsafe_allow_html=True,
    )
    if SOURCECODE_SCRIPT.is_file():
        st.caption(f"Standalone source: `sourcecode/lab07_segmentation/{SOURCECODE_SCRIPT.name}`")

    ensure_samples()
    method = st.selectbox(
        "Technique",
        [
            "Thresholding (Otsu / adaptive)",
            "Region-based (growing + watershed)",
            "Edge-based (Canny + contours)",
            "Semantic (DeepLabV3)",
        ],
        key="lab07_method",
    )

    if method.startswith("Thresholding"):
        gray = cv2.imread(str(SAMPLES_DIR / "01_simple_gray.png"), cv2.IMREAD_GRAYSCALE)
        uneven = cv2.imread(
            str(SAMPLES_DIR / "02_uneven_illumination.png"), cv2.IMREAD_GRAYSCALE
        )
        _, otsu = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        adaptive = cv2.adaptiveThreshold(
            uneven, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 35, 5
        )
        _, otsu_u = cv2.threshold(uneven, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        c1, c2 = st.columns(2)
        with c1:
            st.image(gray, use_container_width=True, caption="Simple · Otsu input")
            st.image(otsu, use_container_width=True, caption="Otsu result")
        with c2:
            st.image(uneven, use_container_width=True, caption="Uneven lighting")
            st.image(adaptive, use_container_width=True, caption="Adaptive threshold")
            st.image(otsu_u, use_container_width=True, caption="Global Otsu on uneven (weaker)")

    elif method.startswith("Region"):
        gray = cv2.imread(str(SAMPLES_DIR / "03_touching_objects.png"), cv2.IMREAD_GRAYSCALE)
        tol = st.slider("Region-growing tolerance", 5, 60, 25, key="lab07_tol")
        grown = region_growing(gray, [(160, 140), (160, 210), (180, 320)], tol=tol)
        grown_color = cv2.applyColorMap(
            (grown * 4).clip(0, 255).astype(np.uint8), cv2.COLORMAP_TURBO
        )
        ws, outline = run_watershed(gray)
        c1, c2, c3 = st.columns(3)
        with c1:
            st.image(gray, use_container_width=True, caption="Original")
        with c2:
            st.image(_rgb(grown_color), use_container_width=True, caption="Region growing")
        with c3:
            st.image(_rgb(ws), use_container_width=True, caption="Watershed")
        st.image(_rgb(outline), use_container_width=True, caption="Watershed boundaries")

    elif method.startswith("Edge"):
        path = SAMPLES_DIR / "03_touching_objects.png"
        gray = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
        low = st.slider("Canny low", 20, 150, 80, key="lab07_canny_lo")
        high = st.slider("Canny high", 50, 250, 160, key="lab07_canny_hi")
        edges = cv2.Canny(gray, low, high)
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        canvas = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
        kept = [c for c in contours if cv2.contourArea(c) > 80]
        cv2.drawContours(canvas, kept, -1, (0, 255, 0), 2)
        c1, c2, c3 = st.columns(3)
        with c1:
            st.image(gray, use_container_width=True, caption="Original")
        with c2:
            st.image(edges, use_container_width=True, caption="Canny")
        with c3:
            st.image(_rgb(canvas), use_container_width=True, caption="Contours")

    else:
        scene = SAMPLES_DIR / "04_natural_scene.jpg"
        offline = OUTPUTS_DIR / "06_semantic_deeplab.png"
        run_live = st.checkbox("Run live DeepLabV3 (slower on CPU)", value=False, key="lab07_live")
        if not run_live and offline.is_file():
            st.image(_rgb(cv2.imread(str(offline))), use_container_width=True, caption="Offline DeepLab result")
        elif not scene.is_file():
            st.warning("Natural scene sample missing. Run the standalone Lab 7 script once.")
        else:
            import torch
            from PIL import Image

            model, weights = load_deeplab()
            bgr = cv2.imread(str(scene))
            rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
            inp = weights.transforms()(Image.fromarray(rgb)).unsqueeze(0)
            with torch.inference_mode():
                pred = model(inp)["out"][0].argmax(0).cpu().numpy().astype(np.uint8)
            pred = cv2.resize(pred, (bgr.shape[1], bgr.shape[0]), interpolation=cv2.INTER_NEAREST)
            color_mask = decode_segmap(pred)
            overlay = cv2.addWeighted(
                bgr, 0.55, cv2.cvtColor(color_mask, cv2.COLOR_RGB2BGR), 0.45, 0
            )
            c1, c2, c3 = st.columns(3)
            with c1:
                st.image(_rgb(bgr), use_container_width=True, caption="Input")
            with c2:
                st.image(color_mask, use_container_width=True, caption="Mask")
            with c3:
                st.image(_rgb(overlay), use_container_width=True, caption="Overlay")

    with st.expander("Questions to answer", expanded=True):
        st.markdown(
            """
            **Thresholding** — split by intensity. Fast on high-contrast images; weak under uneven lighting.  

            **Region-based** — grow/split by similarity (growing, watershed). Separates touching objects; seed choice / over-segmentation can hurt.  

            **Edge-based** — Canny + contours. Good when borders are clear; noisy or broken edges fail.  

            **Semantic** — label every pixel (DeepLab). Rich scene understanding; heavier compute and needs a strong model.
            """
        )
