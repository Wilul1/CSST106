"""
Lab Activity 1 — Image Manipulation (CSST106)

Functional OpenCV laboratory matching Lab Experiment 01:
Part 1 — load/explore image, shape, BGR, grayscale, pixel values
Part 2 — crop ROI, resize, rotate 90°
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np
import streamlit as st

from modules.base import ExperimentSpec

SPEC = ExperimentSpec(
    module_id="image_processing",
    title="Image Processing",
    short_label="01 · Image Processing",
    description=(
        "Lab Activity 1: load and explore digital images, convert color spaces, "
        "inspect pixels, and perform crop, resize, and rotate operations with OpenCV."
    ),
    topic="Image Manipulation",
    status="implemented",
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SAMPLES_DIR = PROJECT_ROOT / "assets" / "samples"
DEMO_IMAGE_PATH = SAMPLES_DIR / "lab01_demo_bgr.png"


@dataclass
class ImageInfo:
    height: int
    width: int
    channels: int
    dtype: str
    color_order: str

    @property
    def shape_label(self) -> str:
        if self.channels <= 1:
            return f"({self.height}, {self.width})"
        return f"({self.height}, {self.width}, {self.channels})"


def ensure_demo_image() -> Path:
    SAMPLES_DIR.mkdir(parents=True, exist_ok=True)
    if DEMO_IMAGE_PATH.is_file():
        return DEMO_IMAGE_PATH

    img = np.zeros((240, 320, 3), dtype=np.uint8)
    cv2.rectangle(img, (20, 20), (140, 120), (255, 0, 0), -1)  # B
    cv2.rectangle(img, (160, 20), (300, 120), (0, 255, 0), -1)  # G
    cv2.rectangle(img, (20, 140), (140, 220), (0, 0, 255), -1)  # R
    cv2.rectangle(img, (160, 140), (300, 220), (0, 255, 255), -1)  # Y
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
    cv2.imwrite(str(DEMO_IMAGE_PATH), img)
    return DEMO_IMAGE_PATH


def load_bgr_from_bytes(data: bytes) -> np.ndarray | None:
    arr = np.frombuffer(data, dtype=np.uint8)
    return cv2.imdecode(arr, cv2.IMREAD_COLOR)


def load_bgr_from_path(path: Path) -> np.ndarray | None:
    return cv2.imread(str(path), cv2.IMREAD_COLOR)


def describe_image(image: np.ndarray) -> ImageInfo:
    if image.ndim == 2:
        height, width = image.shape
        return ImageInfo(height, width, 1, str(image.dtype), "Grayscale")
    height, width, channels = image.shape
    order = "BGR (OpenCV default)" if channels == 3 else f"{channels} channels"
    return ImageInfo(height, width, channels, str(image.dtype), order)


def to_rgb(image: np.ndarray) -> np.ndarray:
    if image.ndim == 2:
        return cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
    return cv2.cvtColor(image, cv2.COLOR_BGR2RGB)


def encode_png(image: np.ndarray) -> bytes:
    ok, buf = cv2.imencode(".png", image)
    if not ok:
        raise ValueError("Failed to encode PNG.")
    return buf.tobytes()


def render_results_preview() -> None:
    """Show Lab 1 OpenCV results inside the document View panel."""
    path = ensure_demo_image()
    image = load_bgr_from_path(path)
    if image is None:
        st.warning("Could not load the Lab 1 demo image for results preview.")
        return

    info = describe_image(image)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    cropped = image[20:110, 20:150].copy()
    resized = cv2.resize(image, (160, 120), interpolation=cv2.INTER_AREA)
    rotated = cv2.rotate(image, cv2.ROTATE_90_CLOCKWISE)

    st.caption(
        f"OpenCV output · `{path.name}` · shape `{info.shape_label}` · {info.color_order}"
    )

    r1, r2 = st.columns(2)
    with r1:
        st.image(to_rgb(image), use_container_width=True, caption="Original (BGR→RGB display)")
    with r2:
        st.image(to_rgb(gray), use_container_width=True, caption="Grayscale")

    r3, r4, r5 = st.columns(3)
    with r3:
        st.image(to_rgb(cropped), use_container_width=True, caption=f"Cropped ROI {cropped.shape}")
    with r4:
        st.image(to_rgb(resized), use_container_width=True, caption="Resized 160×120")
    with r5:
        st.image(to_rgb(rotated), use_container_width=True, caption=f"Rotated 90° {rotated.shape}")

    st.download_button(
        "Download grayscale result",
        data=encode_png(gray),
        file_name="lab01_view_grayscale.png",
        mime="image/png",
        key="view_lab01_gray_dl",
    )


def _load_working_image() -> tuple[np.ndarray | None, str]:
    st.markdown("### Input")
    st.caption("Hands-on: load a color image with OpenCV (`cv2.imread` / decode).")

    source = st.radio(
        "Choose image source",
        ["Use demo sample (recommended)", "Upload my image"],
        horizontal=True,
        key="lab01_source",
    )

    if source.startswith("Upload"):
        uploaded = st.file_uploader(
            "Upload JPG / PNG / BMP",
            type=["jpg", "jpeg", "png", "bmp"],
            key="lab01_uploader",
        )
        if uploaded is None:
            st.warning("Upload an image to run the laboratory activity.")
            return None, ""
        image = load_bgr_from_bytes(uploaded.getvalue())
        if image is None:
            st.error("OpenCV could not decode that file.")
            return None, uploaded.name
        return image, uploaded.name

    path = ensure_demo_image()
    image = load_bgr_from_path(path)
    st.success(f"Loaded demo image with OpenCV: `{path.relative_to(PROJECT_ROOT)}`")
    return image, path.name


def render() -> None:
    """Run Lab Activity 1 as a guided interactive laboratory."""
    st.markdown(
        '<h2 class="vl-section-title">Laboratory Activity 1 — Image Manipulation</h2>',
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <p class="vl-section-sub">
          CSST106 · Perception and Computer Vision · Week 1–2<br/>
          This module executes the lab guide with OpenCV — not a placeholder.
        </p>
        """,
        unsafe_allow_html=True,
    )

    image_bgr, source_name = _load_working_image()
    if image_bgr is None:
        return

    info = describe_image(image_bgr)
    gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY)

    # ── Part 1 ──────────────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("### Part 1 — Understanding Digital Images")

    st.markdown("#### 1. Load and explore the image")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Height", info.height)
    c2.metric("Width", info.width)
    c3.metric("Channels", info.channels)
    c4.metric("dtype", info.dtype)

    st.code(
        f"img.shape = {info.shape_label}\n"
        f"color order = {info.color_order}\n"
        f"# Channel 0 = Blue, 1 = Green, 2 = Red (OpenCV BGR)",
        language="python",
    )

    left, right = st.columns(2)
    with left:
        st.markdown("**Original color image** (shown as RGB for display)")
        st.image(to_rgb(image_bgr), use_container_width=True, caption=source_name)
    with right:
        st.markdown("**Grayscale conversion** (`cv2.COLOR_BGR2GRAY`)")
        st.image(to_rgb(gray), use_container_width=True, caption=f"shape {gray.shape}")

    st.markdown("#### 2. Explore pixel values")
    max_x, max_y = info.width - 1, info.height - 1
    pc1, pc2 = st.columns(2)
    with pc1:
        px = st.slider("X (column)", 0, max_x, min(40, max_x), key="lab01_x")
    with pc2:
        py = st.slider("Y (row)", 0, max_y, min(40, max_y), key="lab01_y")

    bgr = image_bgr[py, px]
    b, g, r = int(bgr[0]), int(bgr[1]), int(bgr[2])
    gray_val = int(gray[py, px])
    st.write(
        f"Pixel at **(x={px}, y={py})** → "
        f"BGR = **({b}, {g}, {r})** · Grayscale intensity = **{gray_val}**"
    )

    st.markdown("#### 3. Change a pixel value")
    edit = st.checkbox("Apply a new BGR color at the selected pixel", value=True, key="lab01_edit")
    pixel_result = image_bgr.copy()
    if edit:
        bc, gc, rc = st.columns(3)
        with bc:
            nb = st.slider("Blue", 0, 255, 0, key="lab01_b")
        with gc:
            ng = st.slider("Green", 0, 255, 255, key="lab01_g")
        with rc:
            nr = st.slider("Red", 0, 255, 255, key="lab01_r")
        pixel_result[py, px] = (nb, ng, nr)
        # Visible marker for large images
        marked = pixel_result.copy()
        cv2.drawMarker(
            marked,
            (px, py),
            (255, 255, 255),
            markerType=cv2.MARKER_CROSS,
            markerSize=16,
            thickness=2,
        )
        st.image(
            to_rgb(marked),
            use_container_width=True,
            caption=f"Pixel ({px},{py}) set to BGR=({nb},{ng},{nr})",
        )
    else:
        st.caption("Enable the checkbox to modify the selected pixel.")

    # ── Part 2 ──────────────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("### Part 2 — Basic Image Operations")

    st.markdown("#### 4. Crop a region of interest (ROI)")
    default_w = min(120, info.width)
    default_h = min(90, info.height)
    cc1, cc2, cc3, cc4 = st.columns(4)
    with cc1:
        cx = st.number_input("Crop X", 0, max_x, 20 if info.width > 20 else 0, key="lab01_cx")
    with cc2:
        cy = st.number_input("Crop Y", 0, max_y, 20 if info.height > 20 else 0, key="lab01_cy")
    with cc3:
        cw = st.number_input("Crop W", 1, info.width, default_w, key="lab01_cw")
    with cc4:
        ch = st.number_input("Crop H", 1, info.height, default_h, key="lab01_ch")

    x0 = int(max(0, min(cx, info.width - 1)))
    y0 = int(max(0, min(cy, info.height - 1)))
    x1 = int(max(x0 + 1, min(x0 + cw, info.width)))
    y1 = int(max(y0 + 1, min(y0 + ch, info.height)))
    cropped = image_bgr[y0:y1, x0:x1].copy()

    # Preview crop rectangle on original
    crop_preview = image_bgr.copy()
    cv2.rectangle(crop_preview, (x0, y0), (x1 - 1, y1 - 1), (0, 255, 255), 2)
    cp1, cp2 = st.columns(2)
    with cp1:
        st.image(to_rgb(crop_preview), use_container_width=True, caption="ROI marked on original")
    with cp2:
        st.image(to_rgb(cropped), use_container_width=True, caption=f"Cropped ROI shape {cropped.shape}")

    st.markdown("#### 5. Resize the image")
    scale = st.slider("Scale percent", 10, 200, 50, key="lab01_scale")
    new_w = max(1, int(info.width * scale / 100))
    new_h = max(1, int(info.height * scale / 100))
    resized = cv2.resize(image_bgr, (new_w, new_h), interpolation=cv2.INTER_AREA)
    st.image(
        to_rgb(resized),
        use_container_width=True,
        caption=f"Resized to {new_w}×{new_h} (scale {scale}%)",
    )

    st.markdown("#### 6. Rotate the image by 90°")
    direction = st.radio(
        "Rotation",
        ["Clockwise (cv2.ROTATE_90_CLOCKWISE)", "Counter-clockwise (cv2.ROTATE_90_COUNTERCLOCKWISE)"],
        horizontal=True,
        key="lab01_rot",
    )
    if direction.startswith("Clockwise"):
        rotated = cv2.rotate(image_bgr, cv2.ROTATE_90_CLOCKWISE)
    else:
        rotated = cv2.rotate(image_bgr, cv2.ROTATE_90_COUNTERCLOCKWISE)
    st.image(
        to_rgb(rotated),
        use_container_width=True,
        caption=f"Rotated result shape {rotated.shape}",
    )

    # ── Summary / downloads for report screenshots ──────────────────────────
    st.markdown("---")
    st.markdown("### Results for your laboratory report")
    st.markdown(
        "Download these outputs for your hardcopy report screenshots "
        "(original, grayscale, and manipulated images)."
    )

    d1, d2, d3, d4 = st.columns(4)
    with d1:
        st.download_button(
            "Original PNG",
            data=encode_png(image_bgr),
            file_name="lab01_original.png",
            mime="image/png",
            key="dl_orig",
            use_container_width=True,
        )
    with d2:
        st.download_button(
            "Grayscale PNG",
            data=encode_png(gray),
            file_name="lab01_grayscale.png",
            mime="image/png",
            key="dl_gray",
            use_container_width=True,
        )
    with d3:
        st.download_button(
            "Cropped ROI PNG",
            data=encode_png(cropped),
            file_name="lab01_crop.png",
            mime="image/png",
            key="dl_crop",
            use_container_width=True,
        )
    with d4:
        st.download_button(
            "Rotated PNG",
            data=encode_png(rotated),
            file_name="lab01_rotated.png",
            mime="image/png",
            key="dl_rot",
            use_container_width=True,
        )

    with st.expander("Summary discussion points (from lab guide)", expanded=False):
        st.markdown(
            """
            - How images are digitally represented and manipulated (pixel arrays, shape, dtype)
            - Significance of color channels and pixel values (BGR in OpenCV)
            - Real-life applications: medical imaging, robotics, surveillance, photo editing
            """
        )
