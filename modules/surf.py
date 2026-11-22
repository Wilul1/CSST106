"""
Lab Activity 4 — SURF / Feature Detection (CSST106)

OpenCV implementation notes:
- Classic SURF is patented and excluded unless OpenCV is built with NONFREE.
- This module attempts SURF, then runs the lab's required comparison with
  SIFT + ORB, feature matching, and upright-style detection.
"""

from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np
import streamlit as st

from modules.base import ExperimentSpec

SPEC = ExperimentSpec(
    module_id="surf",
    title="SURF Feature Detection",
    short_label="04 · SURF Feature Detection",
    description=(
        "Lab Activity 4: detect keypoints/descriptors, compare SURF/SIFT/ORB, "
        "and match features between two images with OpenCV."
    ),
    topic="SURF feature detection",
    status="implemented",
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SAMPLES_DIR = PROJECT_ROOT / "assets" / "samples"
DEMO_A = SAMPLES_DIR / "lab04_surf_a.png"
DEMO_B = SAMPLES_DIR / "lab04_surf_b.png"
SOURCECODE_SCRIPT = PROJECT_ROOT / "sourcecode" / "lab04_surf" / "lab04_surf.py"


def ensure_demo_images() -> tuple[Path, Path]:
    SAMPLES_DIR.mkdir(parents=True, exist_ok=True)
    if not DEMO_A.is_file():
        img = np.full((300, 400, 3), 240, dtype=np.uint8)
        cv2.rectangle(img, (60, 50), (180, 170), (40, 40, 180), -1)
        cv2.circle(img, (280, 110), 45, (40, 150, 40), -1)
        cv2.putText(img, "VisionLab A", (110, 250), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (20, 20, 20), 2)
        cv2.imwrite(str(DEMO_A), img)
    if not DEMO_B.is_file():
        base = cv2.imread(str(DEMO_A))
        h, w = base.shape[:2]
        M = cv2.getRotationMatrix2D((w / 2, h / 2), 15, 0.9)
        M[0, 2] += 20
        M[1, 2] += 10
        warped = cv2.warpAffine(base, M, (w, h), borderValue=(240, 240, 240))
        cv2.putText(warped, "VisionLab B", (110, 250), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (20, 20, 20), 2)
        cv2.imwrite(str(DEMO_B), warped)
    return DEMO_A, DEMO_B


def encode_png(image: np.ndarray) -> bytes:
    ok, buf = cv2.imencode(".png", image)
    if not ok:
        raise ValueError("Failed to encode PNG.")
    return buf.tobytes()


def load_gray_bytes(data: bytes) -> np.ndarray | None:
    arr = np.frombuffer(data, dtype=np.uint8)
    return cv2.imdecode(arr, cv2.IMREAD_GRAYSCALE)


def try_surf(hessian: int):
    if not hasattr(cv2, "xfeatures2d"):
        return None, "OpenCV xfeatures2d is not available in this install."
    try:
        return cv2.xfeatures2d.SURF_create(hessianThreshold=int(hessian)), None
    except Exception as exc:  # noqa: BLE001
        return None, str(exc)


def draw_kp(gray: np.ndarray, detector, bgr_color=(0, 0, 255)) -> tuple[np.ndarray, int, np.ndarray | None]:
    kps, desc = detector.detectAndCompute(gray, None)
    out = cv2.drawKeypoints(
        gray,
        kps,
        None,
        bgr_color,
        cv2.DRAW_MATCHES_FLAGS_DRAW_RICH_KEYPOINTS,
    )
    return out, len(kps or []), desc


def render_results_preview() -> None:
    path_a, _path_b = ensure_demo_images()
    gray = cv2.imread(str(path_a), cv2.IMREAD_GRAYSCALE)
    if gray is None:
        st.warning("Could not load Lab 4 demo image.")
        return
    orb = cv2.ORB_create(nfeatures=400)
    drawn, n, _ = draw_kp(gray, orb, (255, 128, 0))
    st.caption(f"Feature preview (ORB fallback) · {n} keypoints")
    st.image(drawn, use_container_width=True)


def render() -> None:
    st.markdown(
        '<h2 class="vl-section-title">Laboratory Activity 4 — SURF Feature Detection</h2>',
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <p class="vl-section-sub">
          CSST106 · Computer Vision and Perception · Week 6<br/>
          Keypoints, descriptors, matching, and SIFT/ORB comparison with OpenCV.
        </p>
        """,
        unsafe_allow_html=True,
    )
    if SOURCECODE_SCRIPT.is_file():
        st.caption(f"Standalone source: `sourcecode/lab04_surf/{SOURCECODE_SCRIPT.name}`")

    ensure_demo_images()
    source = st.radio(
        "Image source",
        ["Use demo pair (recommended)", "Upload one image"],
        horizontal=True,
        key="lab04_source",
    )

    if source.startswith("Upload"):
        uploaded = st.file_uploader("Upload JPG/PNG", type=["jpg", "jpeg", "png"], key="lab04_up")
        if uploaded is None:
            st.warning("Upload an image to continue.")
            return
        gray_a = load_gray_bytes(uploaded.getvalue())
        gray_b = gray_a
        if gray_a is None:
            st.error("Could not decode image.")
            return
        name_a, name_b = uploaded.name, "(same image)"
    else:
        path_a, path_b = ensure_demo_images()
        gray_a = cv2.imread(str(path_a), cv2.IMREAD_GRAYSCALE)
        gray_b = cv2.imread(str(path_b), cv2.IMREAD_GRAYSCALE)
        name_a, name_b = path_a.name, path_b.name

    st.markdown("---")
    st.markdown("### 1. Try SURF (if available)")
    hessian = st.slider("Hessian threshold (SURF) / sensitivity control", 100, 1000, 400, 50, key="lab04_hess")
    surf, surf_err = try_surf(hessian)
    if surf is None:
        st.info(
            "SURF is patented and excluded from this OpenCV build "
            "(needs NONFREE). The lab notes say we can use ORB as a free "
            "alternative — so the rest of the activity uses **SIFT + ORB**."
        )
        if surf_err:
            st.caption(f"OpenCV message: {surf_err[:180]}")
    else:
        drawn, n, _ = draw_kp(gray_a, surf, (255, 0, 0))
        st.success(f"SURF worked · keypoints: {n}")
        st.image(drawn, use_container_width=True, caption=f"SURF keypoints · {name_a}")

    st.markdown("---")
    st.markdown("### 2. Compare SIFT and ORB on the same image")
    # Use hessian slider as a shared "strictness" control for comparison.
    # Higher hessian-like strictness → fewer keypoints.
    sift_contrast = max(0.02, min(0.12, 0.12 - (hessian - 100) / 1000 * 0.08))
    orb_n = int(np.interp(hessian, [100, 1000], [900, 200]))
    sift = cv2.SIFT_create(contrastThreshold=float(sift_contrast))
    orb = cv2.ORB_create(nfeatures=int(orb_n))

    sift_img, n_sift, _ = draw_kp(gray_a, sift, (0, 255, 0))
    orb_img, n_orb, _ = draw_kp(gray_a, orb, (255, 128, 0))

    c1, c2, c3 = st.columns(3)
    with c1:
        st.image(gray_a, use_container_width=True, caption=f"Original · {name_a}")
    with c2:
        st.image(sift_img, use_container_width=True, caption=f"SIFT · {n_sift} keypoints")
    with c3:
        st.image(orb_img, use_container_width=True, caption=f"ORB · {n_orb} keypoints")

    st.caption(
        f"Strictness control linked to Hessian slider → SIFT contrastThreshold≈{sift_contrast:.3f}, "
        f"ORB nfeatures={orb_n}. Higher strictness usually means fewer points."
    )

    st.markdown("---")
    st.markdown("### 3. Feature matching between two images (ORB)")
    st.caption(f"Matching `{name_a}` ↔ `{name_b}`")
    orb_m = cv2.ORB_create(nfeatures=800)
    kp1, des1 = orb_m.detectAndCompute(gray_a, None)
    kp2, des2 = orb_m.detectAndCompute(gray_b, None)
    if des1 is None or des2 is None:
        st.warning("Not enough descriptors to match.")
    else:
        bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
        matches = sorted(bf.match(des1, des2), key=lambda m: m.distance)[:50]
        matched = cv2.drawMatches(
            gray_a,
            kp1,
            gray_b,
            kp2,
            matches,
            None,
            flags=cv2.DrawMatchesFlags_NOT_DRAW_SINGLE_POINTS,
        )
        st.image(matched, use_container_width=True, caption=f"Top {len(matches)} ORB matches")
        st.download_button(
            "Download matching PNG",
            data=encode_png(matched),
            file_name="lab04_matches.png",
            mime="image/png",
            key="lab04_dl_match",
        )

    st.markdown("---")
    st.markdown("### 4. Upright-style detection")
    st.markdown(
        "U-SURF skips orientation assignment when rotation invariance is not needed. "
        "Here we show ORB keypoints as the free upright-friendly detector option."
    )
    upright_img, n_up, _ = draw_kp(gray_a, cv2.ORB_create(nfeatures=orb_n), (0, 128, 255))
    st.image(upright_img, use_container_width=True, caption=f"Upright-style ORB · {n_up} keypoints")

    with st.expander("Questions to answer", expanded=True):
        st.markdown(
            f"""
            **1. What effect does changing the Hessian threshold have on keypoints?**  
            If I raise the threshold, SURF (or our strictness control) keeps only the
            stronger blob responses, so I get fewer keypoints. If I lower it, weaker
            points also pass, so I see more keypoints — but some of them can be noise.

            **2. What are SURF descriptors used for, and why are they important?**  
            Descriptors are the numeric “fingerprint” of each keypoint. They matter
            because matching is done by comparing those vectors between images, not
            just by looking at the keypoint coordinates. Without descriptors, I can’t
            reliably say “this corner in image A is the same place in image B.”

            **3. How does SURF compare to SIFT and ORB?**  
            From class/notes: SURF is meant to be a faster alternative to SIFT while
            staying fairly robust. ORB is free/open and usually the fastest of the
            three, but it can be a bit less distinctive. In this lab build SURF was
            blocked because it’s patented, so I compared **SIFT ({n_sift} pts)** and
            **ORB ({n_orb} pts)** on the same image and used ORB for matching.
            """
        )

    d1, d2, d3 = st.columns(3)
    with d1:
        st.download_button(
            "SIFT keypoints PNG",
            data=encode_png(sift_img),
            file_name="lab04_sift.png",
            mime="image/png",
            key="lab04_dl_sift",
            use_container_width=True,
        )
    with d2:
        st.download_button(
            "ORB keypoints PNG",
            data=encode_png(orb_img),
            file_name="lab04_orb.png",
            mime="image/png",
            key="lab04_dl_orb",
            use_container_width=True,
        )
    with d3:
        st.download_button(
            "Upright-style PNG",
            data=encode_png(upright_img),
            file_name="lab04_upright.png",
            mime="image/png",
            key="lab04_dl_up",
            use_container_width=True,
        )
