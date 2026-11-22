"""
Lab Activity — Edge Detection (CSST106)

Functional OpenCV laboratory:
- Gaussian blur preprocessing
- Sobel edge detection (X, Y, magnitude)
- Canny edge detection with adjustable thresholds
- Side-by-side comparison for laboratory reports
"""

from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np
import streamlit as st

from modules.base import ExperimentSpec

SPEC = ExperimentSpec(
    module_id="edge_detection",
    title="Edge Detection",
    short_label="02 · Edge Detection",
    description=(
        "Lab Activity: preprocess images, apply Sobel and Canny edge detectors, "
        "and compare edge maps with OpenCV."
    ),
    topic="Edge Detection Technique",
    status="implemented",
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SAMPLES_DIR = PROJECT_ROOT / "assets" / "samples"
DEMO_IMAGE_PATH = SAMPLES_DIR / "lab02_edge_demo.png"
SOURCECODE_SCRIPT = (
    PROJECT_ROOT / "sourcecode" / "lab02_edge_detection" / "lab02_edge_detection.py"
)


def ensure_demo_image() -> Path:
    SAMPLES_DIR.mkdir(parents=True, exist_ok=True)
    if DEMO_IMAGE_PATH.is_file():
        return DEMO_IMAGE_PATH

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


def compute_edges(
    gray: np.ndarray,
    *,
    blur_ksize: int = 3,
    canny_low: int = 100,
    canny_high: int = 200,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    k = blur_ksize if blur_ksize % 2 == 1 else blur_ksize + 1
    blurred = cv2.GaussianBlur(gray, (k, k), 0)
    sobelx = cv2.Sobel(blurred, cv2.CV_64F, 1, 0, ksize=3)
    sobely = cv2.Sobel(blurred, cv2.CV_64F, 0, 1, ksize=3)
    sobel = cv2.magnitude(sobelx, sobely)
    sobel_u8 = cv2.normalize(sobel, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    canny = cv2.Canny(blurred, canny_low, canny_high)
    sobelx_u8 = cv2.convertScaleAbs(sobelx)
    sobely_u8 = cv2.convertScaleAbs(sobely)
    return blurred, sobelx_u8, sobely_u8, sobel_u8, canny


def render_results_preview() -> None:
    """Compact Sobel/Canny preview for document View panel."""
    path = ensure_demo_image()
    gray = load_gray_from_path(path)
    if gray is None:
        st.warning("Could not load the Lab 2 demo image.")
        return
    _blur, _sx, _sy, sobel, canny = compute_edges(gray)
    st.caption(f"Edge detection preview · `{path.name}` · shape `{gray.shape}`")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.image(gray, use_container_width=True, caption="Original (gray)")
    with c2:
        st.image(sobel, use_container_width=True, caption="Sobel")
    with c3:
        st.image(canny, use_container_width=True, caption="Canny")


def _load_working_image() -> tuple[np.ndarray | None, str]:
    st.markdown("### Input")
    st.caption("Load an image in grayscale for edge detection (`cv2.IMREAD_GRAYSCALE`).")

    source = st.radio(
        "Choose image source",
        ["Use demo sample (recommended)", "Upload my image"],
        horizontal=True,
        key="lab02_source",
    )

    if source.startswith("Upload"):
        uploaded = st.file_uploader(
            "Upload JPG / PNG / BMP",
            type=["jpg", "jpeg", "png", "bmp"],
            key="lab02_uploader",
        )
        if uploaded is None:
            st.warning("Upload an image to run the laboratory activity.")
            return None, ""
        image = load_gray_from_bytes(uploaded.getvalue())
        if image is None:
            st.error("OpenCV could not decode that file as grayscale.")
            return None, uploaded.name
        return image, uploaded.name

    path = ensure_demo_image()
    image = load_gray_from_path(path)
    st.success(f"Loaded demo image: `{path.relative_to(PROJECT_ROOT)}`")
    return image, path.name


def render() -> None:
    """Run Lab Activity Edge Detection as a guided interactive laboratory."""
    st.markdown(
        '<h2 class="vl-section-title">Laboratory Activity — Edge Detection</h2>',
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <p class="vl-section-sub">
          CSST106 · Perception and Computer Vision · Weeks 3–4<br/>
          Sobel and Canny edge detectors with OpenCV — not a placeholder.
        </p>
        """,
        unsafe_allow_html=True,
    )
    if SOURCECODE_SCRIPT.is_file():
        st.caption(
            f"Standalone source: `sourcecode/lab02_edge_detection/"
            f"{SOURCECODE_SCRIPT.name}`"
        )

    gray, source_name = _load_working_image()
    if gray is None:
        return

    st.markdown("---")
    st.markdown("### 1. Preprocess — Gaussian blur")
    blur_k = st.slider("Gaussian kernel size", 1, 9, 3, step=2, key="lab02_blur")
    canny_low = st.slider("Canny low threshold", 0, 255, 100, key="lab02_low")
    canny_high = st.slider("Canny high threshold", 0, 255, 200, key="lab02_high")
    if canny_high < canny_low:
        canny_high = canny_low

    blurred, sobelx, sobely, sobel, canny = compute_edges(
        gray,
        blur_ksize=blur_k,
        canny_low=canny_low,
        canny_high=canny_high,
    )

    p1, p2 = st.columns(2)
    with p1:
        st.image(gray, use_container_width=True, caption=f"Original gray · {source_name}")
    with p2:
        st.image(
            blurred,
            use_container_width=True,
            caption=f"GaussianBlur ksize=({blur_k},{blur_k})",
        )

    st.markdown("---")
    st.markdown("### 2. Sobel edge detection")
    st.code(
        "sobelx = cv2.Sobel(img_blur, cv2.CV_64F, 1, 0, ksize=3)\n"
        "sobely = cv2.Sobel(img_blur, cv2.CV_64F, 0, 1, ksize=3)\n"
        "sobel = cv2.magnitude(sobelx, sobely)",
        language="python",
    )
    s1, s2, s3 = st.columns(3)
    with s1:
        st.image(sobelx, use_container_width=True, caption="Sobel X")
    with s2:
        st.image(sobely, use_container_width=True, caption="Sobel Y")
    with s3:
        st.image(sobel, use_container_width=True, caption="Sobel magnitude")

    st.markdown("---")
    st.markdown("### 3. Canny edge detection")
    st.code(
        f"edges = cv2.Canny(img_blur, {canny_low}, {canny_high})",
        language="python",
    )
    st.image(
        canny,
        use_container_width=True,
        caption=f"Canny edges (low={canny_low}, high={canny_high})",
    )

    st.markdown("---")
    st.markdown("### 4. Side-by-side comparison")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.image(gray, use_container_width=True, caption="Original")
    with c2:
        st.image(sobel, use_container_width=True, caption="Sobel")
    with c3:
        st.image(canny, use_container_width=True, caption="Canny")

    with st.expander("Differences between Sobel and Canny (discussion)", expanded=True):
        st.markdown(
            """
            - **Sobel** computes image gradients along X/Y and combines them into a
              magnitude map. Edges appear as broad intensity responses and are
              sensitive to noise unless blurred first.
            - **Canny** uses gradient magnitude plus non-maximum suppression and
              dual-threshold hysteresis, producing thinner, cleaner edge contours
              that better outline object boundaries.
            - Use Sobel when you need directional gradient information; use Canny
              when you need crisp binary edge maps for further CV tasks
              (contours, object outlines, feature prep).
            """
        )

    st.markdown("### Results for your laboratory report")
    d1, d2, d3, d4 = st.columns(4)
    with d1:
        st.download_button(
            "Original gray PNG",
            data=encode_png(gray),
            file_name="lab02_original_gray.png",
            mime="image/png",
            key="lab02_dl_gray",
            use_container_width=True,
        )
    with d2:
        st.download_button(
            "Sobel PNG",
            data=encode_png(sobel),
            file_name="lab02_sobel.png",
            mime="image/png",
            key="lab02_dl_sobel",
            use_container_width=True,
        )
    with d3:
        st.download_button(
            "Canny PNG",
            data=encode_png(canny),
            file_name="lab02_canny.png",
            mime="image/png",
            key="lab02_dl_canny",
            use_container_width=True,
        )
    with d4:
        h, w = gray.shape[:2]
        panel = np.zeros((h, w * 3), dtype=np.uint8)
        panel[:, 0:w] = gray
        panel[:, w : 2 * w] = sobel
        panel[:, 2 * w : 3 * w] = canny
        st.download_button(
            "Comparison PNG",
            data=encode_png(panel),
            file_name="lab02_comparison.png",
            mime="image/png",
            key="lab02_dl_cmp",
            use_container_width=True,
        )
