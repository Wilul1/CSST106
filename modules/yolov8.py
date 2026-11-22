"""
Lab Activity 6 — YOLOv11 Object Detection (CSST106)

Uses Ultralytics YOLOv11n for pretrained inference.
Custom-train outputs from the standalone lab script can be previewed here.
"""

from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np
import streamlit as st

from modules.base import ExperimentSpec

SPEC = ExperimentSpec(
    module_id="yolov8",
    title="YOLOv8 Object Detection",
    short_label="06 · YOLOv8 Object Detection",
    description=(
        "Lab Activity 6: pretrained YOLOv11 detection, custom YOLO-format dataset "
        "workflow, and inference with Ultralytics."
    ),
    topic="Object detection (YOLOv11)",
    status="implemented",
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
LAB_DIR = PROJECT_ROOT / "sourcecode" / "lab06_yolov8"
WEIGHTS = LAB_DIR / "weights" / "yolo11n.pt"
CUSTOM_BEST = LAB_DIR / "runs" / "detect" / "train" / "weights" / "best.pt"
SAMPLES_DIR = LAB_DIR / "samples"
OUTPUTS_DIR = LAB_DIR / "outputs"
SOURCECODE_SCRIPT = LAB_DIR / "lab06_yolov8.py"


@st.cache_resource(show_spinner="Loading YOLO model…")
def load_yolo(weights_path: str):
    from ultralytics import YOLO

    return YOLO(weights_path)


def _bgr_to_rgb(img: np.ndarray) -> np.ndarray:
    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)


def _load_image_bgr() -> tuple[np.ndarray | None, str]:
    st.markdown("### Input image")
    source = st.radio(
        "Choose image source",
        ["Use lab sample", "Upload my image"],
        horizontal=True,
        key="lab06_source",
    )
    if source.startswith("Upload"):
        up = st.file_uploader("Upload JPG/PNG", type=["jpg", "jpeg", "png"], key="lab06_up")
        if up is None:
            return None, ""
        arr = np.frombuffer(up.read(), dtype=np.uint8)
        img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
        return img, up.name

    samples = sorted(SAMPLES_DIR.glob("*.jpg")) + sorted(SAMPLES_DIR.glob("*.png"))
    if not samples:
        st.warning("No sample images yet. Run `sourcecode/lab06_yolov8/lab06_yolov8.py` once.")
        return None, ""
    names = [p.name for p in samples]
    choice = st.selectbox("Sample", names, key="lab06_sample")
    path = SAMPLES_DIR / choice
    return cv2.imread(str(path)), choice


def render_results_preview() -> None:
    preview = OUTPUTS_DIR / "01_pretrained_bus.jpg"
    if preview.is_file():
        st.caption("YOLOv11 pretrained detection preview")
        st.image(_bgr_to_rgb(cv2.imread(str(preview))), use_container_width=True)
    else:
        st.caption("Run the standalone Lab 6 script to generate preview outputs.")


def render() -> None:
    st.markdown(
        '<h2 class="vl-section-title">Laboratory Activity 6 — YOLOv11 Object Detection</h2>',
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <p class="vl-section-sub">
          CSST106 · Computer Vision and Perception · Weeks 8–9<br/>
          Pretrained detection, YOLO-format dataset layout, and custom-model inference.
          Guide filename says YOLOv8; implementation uses <b>YOLOv11n</b> as in the lab body.
        </p>
        """,
        unsafe_allow_html=True,
    )
    if SOURCECODE_SCRIPT.is_file():
        st.caption(f"Standalone source: `sourcecode/lab06_yolov8/{SOURCECODE_SCRIPT.name}`")

    weights_choice = st.radio(
        "Model weights",
        ["Pretrained YOLOv11n", "Custom-trained best.pt (if available)"],
        horizontal=True,
        key="lab06_weights",
    )
    if weights_choice.startswith("Custom"):
        if not CUSTOM_BEST.is_file():
            st.warning("Custom weights not found. Run the standalone lab script first.")
            return
        weights_path = CUSTOM_BEST
    else:
        if not WEIGHTS.is_file():
            st.info("Downloading / resolving yolo11n.pt on first use…")
            weights_path = Path("yolo11n.pt")
        else:
            weights_path = WEIGHTS

    conf = st.slider("Confidence threshold", 0.1, 0.9, 0.25, 0.05, key="lab06_conf")
    img, label = _load_image_bgr()
    if img is None:
        st.info("Pick or upload an image to run detection.")
        return

    model = load_yolo(str(weights_path))
    results = model.predict(source=img, conf=conf, verbose=False)
    plotted = results[0].plot()
    n = 0 if results[0].boxes is None else len(results[0].boxes)

    c1, c2 = st.columns(2)
    with c1:
        st.image(_bgr_to_rgb(img), use_container_width=True, caption=f"Input · {label}")
    with c2:
        st.image(_bgr_to_rgb(plotted), use_container_width=True, caption=f"Detections · {n} boxes")

    if results[0].boxes is not None and n > 0:
        names = results[0].names
        rows = []
        for box in results[0].boxes:
            cls_id = int(box.cls.item())
            rows.append(
                {
                    "class": names.get(cls_id, str(cls_id)),
                    "confidence": float(box.conf.item()),
                }
            )
        st.dataframe(rows, use_container_width=True)

    st.markdown("### Offline lab artifacts")
    st.caption("Generated by the standalone script (dataset + train/val).")
    gallery = []
    for pattern in ("01_pretrained_*.jpg", "03_train_results.png", "05_custom_*.jpg"):
        gallery.extend(sorted(OUTPUTS_DIR.glob(pattern))[:2])
    if gallery:
        cols = st.columns(min(3, len(gallery)))
        for col, path in zip(cols, gallery[:3]):
            with col:
                im = cv2.imread(str(path))
                if im is not None:
                    st.image(_bgr_to_rgb(im), use_container_width=True, caption=path.name)
    else:
        st.info("No offline outputs yet.")

    with st.expander("Questions to answer", expanded=True):
        st.markdown(
            """
            **What is object detection vs classification?**  
            Detection finds objects *and* where they are (boxes + labels). Classification only
            names the whole image. Example: a street photo — classification might say “street,”
            while detection marks each person, car, and light with its own box.
            """
        )
