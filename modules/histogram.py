"""
Lab Activity 3 — Histogram Equalization & Contrast Adjustment (CSST106)

OpenCV implementation:
- Histogram computation & visualization
- Global histogram equalization (cv2.equalizeHist)
- Linear contrast stretching
- CLAHE (cv2.createCLAHE)
"""

from __future__ import annotations

from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np
import streamlit as st

from modules.base import ExperimentSpec

SPEC = ExperimentSpec(
    module_id="histogram",
    title="Histogram Analysis",
    short_label="03 · Histogram Analysis",
    description=(
        "Lab Activity 3: histogram equalization, contrast stretching, and CLAHE "
        "to improve image contrast with OpenCV."
    ),
    topic="Histogram Equalization and Contrast Adjustment",
    status="implemented",
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SAMPLES_DIR = PROJECT_ROOT / "assets" / "samples"
DEMO_IMAGE_PATH = SAMPLES_DIR / "lab03_histogram_demo.png"
SOURCECODE_SCRIPT = (
    PROJECT_ROOT / "sourcecode" / "lab03_histogram" / "lab03_histogram.py"
)


def ensure_demo_image() -> Path:
    SAMPLES_DIR.mkdir(parents=True, exist_ok=True)
    if DEMO_IMAGE_PATH.is_file():
        return DEMO_IMAGE_PATH
    img = np.full((280, 360), 90, dtype=np.uint8)
    cv2.rectangle(img, (40, 40), (150, 140), 120, -1)
    cv2.circle(img, (250, 100), 50, 70, -1)
    cv2.putText(img, "LOW CONTRAST", (70, 210), cv2.FONT_HERSHEY_SIMPLEX, 0.7, 110, 2)
    noise = np.random.default_rng(0).integers(-8, 9, img.shape, dtype=np.int16)
    img = np.clip(img.astype(np.int16) + noise, 0, 255).astype(np.uint8)
    cv2.imwrite(str(DEMO_IMAGE_PATH), img)
    return DEMO_IMAGE_PATH


def load_gray_from_bytes(data: bytes) -> np.ndarray | None:
    arr = np.frombuffer(data, dtype=np.uint8)
    return cv2.imdecode(arr, cv2.IMREAD_GRAYSCALE)


def load_gray_from_path(path: Path) -> np.ndarray | None:
    return cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)


def encode_png(image: np.ndarray) -> bytes:
    ok, buf = cv2.imencode(".png", image)
    if not ok:
        raise ValueError("Failed to encode PNG.")
    return buf.tobytes()


def contrast_stretch(gray: np.ndarray) -> np.ndarray:
    lo, hi = int(gray.min()), int(gray.max())
    if hi <= lo:
        return gray.copy()
    stretched = (gray.astype(np.float32) - lo) * (255.0 / (hi - lo))
    return np.clip(stretched, 0, 255).astype(np.uint8)


def fig_histograms(images: dict[str, np.ndarray]):
    n = len(images)
    fig, axes = plt.subplots(1, n, figsize=(3.2 * n, 2.6))
    if n == 1:
        axes = [axes]
    for ax, (title, img) in zip(axes, images.items()):
        ax.hist(img.ravel(), bins=256, range=(0, 256), color="#6B8EAD")
        ax.set_title(title, fontsize=9)
        ax.set_xlim(0, 255)
        ax.tick_params(labelsize=7)
    fig.tight_layout()
    return fig


def render_results_preview() -> None:
    path = ensure_demo_image()
    gray = load_gray_from_path(path)
    if gray is None:
        st.warning("Could not load the Lab 3 demo image.")
        return
    eq = cv2.equalizeHist(gray)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(gray)
    st.caption(f"Histogram enhancement preview · `{path.name}`")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.image(gray, use_container_width=True, caption="Original")
    with c2:
        st.image(eq, use_container_width=True, caption="equalizeHist")
    with c3:
        st.image(clahe, use_container_width=True, caption="CLAHE")


def _load_working_image() -> tuple[np.ndarray | None, str]:
    st.markdown("### Input")
    st.caption("Use a low-contrast grayscale image so equalization is easy to notice.")

    source = st.radio(
        "Choose image source",
        ["Use demo sample (recommended)", "Upload my image"],
        horizontal=True,
        key="lab03_source",
    )
    if source.startswith("Upload"):
        uploaded = st.file_uploader(
            "Upload JPG / PNG / BMP",
            type=["jpg", "jpeg", "png", "bmp"],
            key="lab03_uploader",
        )
        if uploaded is None:
            st.warning("Upload an image to run the activity.")
            return None, ""
        image = load_gray_from_bytes(uploaded.getvalue())
        if image is None:
            st.error("OpenCV could not decode that file.")
            return None, uploaded.name
        return image, uploaded.name

    path = ensure_demo_image()
    image = load_gray_from_path(path)
    st.success(f"Loaded demo image: `{path.relative_to(PROJECT_ROOT)}`")
    return image, path.name


def render() -> None:
    st.markdown(
        '<h2 class="vl-section-title">Laboratory Activity 3 — Histogram Equalization</h2>',
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <p class="vl-section-sub">
          CSST106 · Perception and Computer Vision · Weeks 4–5<br/>
          Global equalization, contrast stretching, and CLAHE with OpenCV.
        </p>
        """,
        unsafe_allow_html=True,
    )
    if SOURCECODE_SCRIPT.is_file():
        st.caption(f"Standalone source: `sourcecode/lab03_histogram/{SOURCECODE_SCRIPT.name}`")

    gray, source_name = _load_working_image()
    if gray is None:
        return

    st.markdown("---")
    st.markdown("### Part 1 — Histogram equalization")
    equalized = cv2.equalizeHist(gray)
    c1, c2 = st.columns(2)
    with c1:
        st.image(gray, use_container_width=True, caption=f"Original · {source_name}")
    with c2:
        st.image(equalized, use_container_width=True, caption="cv2.equalizeHist()")

    st.pyplot(
        fig_histograms({"Original": gray, "equalizeHist": equalized}),
        clear_figure=True,
    )

    st.markdown("---")
    st.markdown("### Part 2 — Contrast adjustment")
    clip = st.slider("CLAHE clipLimit", 1.0, 8.0, 2.0, 0.5, key="lab03_clip")
    tile = st.slider("CLAHE tile grid size", 2, 16, 8, key="lab03_tile")
    stretched = contrast_stretch(gray)
    clahe_img = cv2.createCLAHE(
        clipLimit=float(clip), tileGridSize=(int(tile), int(tile))
    ).apply(gray)

    a, b, c = st.columns(3)
    with a:
        st.image(gray, use_container_width=True, caption="Original")
    with b:
        st.image(stretched, use_container_width=True, caption="Contrast stretch")
    with c:
        st.image(clahe_img, use_container_width=True, caption="CLAHE")

    st.pyplot(
        fig_histograms(
            {
                "Original": gray,
                "Stretch": stretched,
                "CLAHE": clahe_img,
            }
        ),
        clear_figure=True,
    )

    st.markdown("---")
    st.markdown("### Observations (student notes)")
    st.markdown(
        """
        After running the demo, the original looks kind of flat/washed out.
        `equalizeHist` makes the whole image punchier, but sometimes it also
        makes the noise more obvious. CLAHE usually keeps local details better
        because it equalizes small tiles instead of the whole image at once.
        Contrast stretching just remaps the current min–max to 0–255, so it
        helps when the intensities are stuck in a narrow range.
        """
    )

    with st.expander("Questions to answer", expanded=True):
        st.markdown(
            """
            **1. What is histogram equalization?**  
            It’s a way to spread out the pixel brightness values so the image
            uses more of the 0–255 range. Basically it redistributes intensities
            to improve contrast.

            **2. Why do we need it?**  
            Some pictures look dull or too dark/bright in one area, so details
            are hard to see. Equalization helps those details show up better for
            us and for later CV steps.

            **3. How does it work?**  
            It builds the histogram of intensities, makes a cumulative
            distribution, then remaps each pixel so the brightness values are
            more evenly spread across the range.

            **4. How does CLAHE work?**  
            CLAHE splits the image into small tiles, equalizes each tile, and
            also clips very high histogram peaks so noise doesn’t get too loud.
            Then it blends the tiles so you don’t get harsh blocky borders.

            **5. Real-world applications?**  
            Medical X-rays/ultrasound, night/low-light photos, satellite images,
            and document scans — anywhere contrast is weak but details matter.
            """
        )

    st.markdown("### Downloads for the hardcopy report")
    d1, d2, d3, d4 = st.columns(4)
    with d1:
        st.download_button(
            "Original",
            data=encode_png(gray),
            file_name="lab03_original.png",
            mime="image/png",
            key="lab03_dl_o",
            use_container_width=True,
        )
    with d2:
        st.download_button(
            "equalizeHist",
            data=encode_png(equalized),
            file_name="lab03_equalize.png",
            mime="image/png",
            key="lab03_dl_e",
            use_container_width=True,
        )
    with d3:
        st.download_button(
            "Contrast stretch",
            data=encode_png(stretched),
            file_name="lab03_stretch.png",
            mime="image/png",
            key="lab03_dl_s",
            use_container_width=True,
        )
    with d4:
        st.download_button(
            "CLAHE",
            data=encode_png(clahe_img),
            file_name="lab03_clahe.png",
            mime="image/png",
            key="lab03_dl_c",
            use_container_width=True,
        )
