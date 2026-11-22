"""
Lab Activity 5 — PCA / Eigenfaces (CSST106)

Uses scikit-learn:
- LFW people dataset (or synthetic fallback)
- PCA eigenfaces
- SVM classification in reduced space
"""

from __future__ import annotations

import time
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import streamlit as st
from sklearn.decomposition import PCA
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split
from sklearn.svm import SVC

from modules.base import ExperimentSpec

SPEC = ExperimentSpec(
    module_id="pca",
    title="PCA in Computer Vision",
    short_label="05 · PCA in Computer Vision",
    description=(
        "Lab Activity 5: Eigenfaces with PCA, variance analysis, and SVM "
        "face recognition in the reduced feature space."
    ),
    topic="PCA / Eigenfaces",
    status="implemented",
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_CACHE = PROJECT_ROOT / "outputs" / "datasets"
SOURCECODE_SCRIPT = PROJECT_ROOT / "sourcecode" / "lab05_pca" / "lab05_pca.py"


@st.cache_data(show_spinner="Loading face dataset…")
def load_faces_cached():
    try:
        from sklearn.datasets import fetch_lfw_people

        DATA_CACHE.mkdir(parents=True, exist_ok=True)
        lfw = fetch_lfw_people(
            min_faces_per_person=70,
            resize=0.4,
            data_home=str(DATA_CACHE),
        )
        return {
            "X": lfw.data,
            "y": lfw.target,
            "images": lfw.images,
            "target_names": lfw.target_names,
            "h": int(lfw.images.shape[1]),
            "w": int(lfw.images.shape[2]),
            "source": "LFW (Labeled Faces in the Wild)",
        }
    except Exception as exc:  # noqa: BLE001
        rng = np.random.default_rng(42)
        h, w = 50, 37
        n_classes = 5
        per_class = 80
        images, labels = [], []
        names = [f"Person_{i}" for i in range(n_classes)]
        for c in range(n_classes):
            base = rng.normal(0.45 + 0.05 * c, 0.08, size=(h, w))
            for _ in range(per_class):
                face = np.clip(base + rng.normal(0, 0.05, size=(h, w)), 0, 1)
                face[12:16, 8:14] += 0.15 + 0.02 * c
                face[12:16, 22:28] += 0.15 + 0.02 * c
                face[30:34, 14:24] += 0.1
                images.append(np.clip(face, 0, 1).astype(np.float32))
                labels.append(c)
        images = np.asarray(images, dtype=np.float32)
        return {
            "X": images.reshape(len(images), -1),
            "y": np.asarray(labels),
            "images": images,
            "target_names": np.asarray(names),
            "h": h,
            "w": w,
            "source": f"synthetic fallback ({exc.__class__.__name__})",
        }


def _gallery_figure(images, titles, h, w, n_row=3, n_col=4):
    fig = plt.figure(figsize=(1.6 * n_col, 2.1 * n_row))
    plt.subplots_adjust(bottom=0, left=0.01, right=0.99, top=0.90, hspace=0.4)
    count = min(len(images), n_row * n_col)
    for i in range(count):
        plt.subplot(n_row, n_col, i + 1)
        plt.imshow(images[i].reshape((h, w)), cmap="gray")
        plt.title(titles[i], size=9)
        plt.xticks(())
        plt.yticks(())
    return fig


def render_results_preview() -> None:
    st.caption("PCA / Eigenfaces preview — open the full Lab 5 activity for the complete pipeline.")
    data = load_faces_cached()
    X_train, _, y_train, _ = train_test_split(
        data["X"], data["y"], test_size=0.2, random_state=42
    )
    n_components = min(30, X_train.shape[0] - 1, X_train.shape[1])
    pca = PCA(n_components=n_components, svd_solver="randomized", whiten=True)
    pca.fit(X_train)
    eigen = pca.components_[:8].reshape((8, data["h"], data["w"]))
    st.pyplot(
        _gallery_figure(
            eigen,
            [f"eigenface {i}" for i in range(8)],
            data["h"],
            data["w"],
            n_row=2,
            n_col=4,
        ),
        clear_figure=True,
    )


def render() -> None:
    st.markdown(
        '<h2 class="vl-section-title">Laboratory Activity 5 — PCA / Eigenfaces</h2>',
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <p class="vl-section-sub">
          CSST106 · Computer Vision and Perception · Weeks 7–8<br/>
          Dimensionality reduction, eigenfaces, variance analysis, and SVM recognition.
        </p>
        """,
        unsafe_allow_html=True,
    )
    if SOURCECODE_SCRIPT.is_file():
        st.caption(f"Standalone source: `sourcecode/lab05_pca/{SOURCECODE_SCRIPT.name}`")

    data = load_faces_cached()
    X, y = data["X"], data["y"]
    h, w = data["h"], data["w"]
    target_names = data["target_names"]
    st.success(
        f"Dataset: **{data['source']}** · "
        f"{X.shape[0]} samples · {X.shape[1]} features ({h}×{w}) · "
        f"{len(target_names)} classes"
    )

    sample_idx = np.linspace(0, len(data["images"]) - 1, 8, dtype=int)
    st.markdown("### Task 1 — Sample faces from the dataset")
    st.pyplot(
        _gallery_figure(
            data["images"][sample_idx],
            [target_names[y[i]] for i in sample_idx],
            h,
            w,
            n_row=2,
            n_col=4,
        ),
        clear_figure=True,
    )

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    max_comp = min(150, X_train.shape[0] - 1, X_train.shape[1])
    n_components = st.slider(
        "PCA n_components",
        min_value=20,
        max_value=int(max_comp),
        value=min(150, int(max_comp)),
        step=5,
        key="lab05_ncomp",
    )

    st.markdown("### Task 2 — Fit PCA (eigenfaces)")
    t0 = time.time()
    pca = PCA(n_components=n_components, svd_solver="randomized", whiten=True)
    pca.fit(X_train)
    X_train_pca = pca.transform(X_train)
    X_test_pca = pca.transform(X_test)
    st.write(f"PCA fitted in **{time.time() - t0:.2f}s** · reduced features: **{n_components}**")

    st.markdown("### Task 3 — Visualize eigenfaces")
    eigenfaces = pca.components_.reshape((n_components, h, w))
    st.pyplot(
        _gallery_figure(
            eigenfaces[:12],
            [f"eigenface {i}" for i in range(12)],
            h,
            w,
        ),
        clear_figure=True,
    )
    st.caption("First 12 eigenfaces (top variance directions).")
    st.pyplot(
        _gallery_figure(
            eigenfaces[-3:],
            [f"eigenface {n_components - 3 + i}" for i in range(3)],
            h,
            w,
            n_row=1,
            n_col=3,
        ),
        clear_figure=True,
    )
    st.caption("Last 3 eigenfaces in this component set (usually finer / noisier detail).")

    st.markdown("### Variance analysis (90% threshold)")
    cum = np.cumsum(pca.explained_variance_ratio_)
    n90 = int(np.searchsorted(cum, 0.90) + 1)
    fig, ax = plt.subplots(figsize=(7, 3.5))
    ax.plot(np.arange(1, len(cum) + 1), cum, color="#4A7C9B")
    ax.axhline(0.90, color="crimson", linestyle="--", label="90%")
    ax.axvline(n90, color="gray", linestyle=":", label=f"{n90} components")
    ax.set_xlabel("Components")
    ax.set_ylabel("Cumulative explained variance")
    ax.legend()
    ax.grid(True, alpha=0.3)
    st.pyplot(fig, clear_figure=True)
    st.info(f"About **{n90}** components are needed to keep ~90% of the variance.")

    st.markdown("### Task 4 — SVM recognition in PCA space")
    t0 = time.time()
    clf = SVC(kernel="rbf", class_weight="balanced")
    clf.fit(X_train_pca, y_train)
    y_pred = clf.predict(X_test_pca)
    st.write(f"SVM fitted in **{time.time() - t0:.2f}s**")
    report = classification_report(
        y_test, y_pred, target_names=target_names, zero_division=0
    )
    st.code(report)

    wrong = np.where(y_pred != y_test)[0]
    st.markdown("### Failure analysis")
    if len(wrong) == 0:
        st.success("No misclassifications on this test split.")
    else:
        idxs = wrong[:6]
        titles = [
            f"true={target_names[y_test[i]]}\npred={target_names[y_pred[i]]}"
            for i in idxs
        ]
        st.pyplot(
            _gallery_figure(X_test[idxs], titles, h, w, n_row=2, n_col=3),
            clear_figure=True,
        )
        st.markdown(
            "My guess for why some fail: weird lighting, face angle, expression, "
            "or accessories (glasses) can push the PCA weights away from that "
            "person’s usual pattern, so the SVM picks the wrong class."
        )

    with st.expander("Questions to answer", expanded=True):
        st.markdown(
            f"""
            **Dimensionality vs variance:** From my plot, around **{n90}** components
            already keep ~90% of the variance.

            **First vs last eigenfaces:** The first ones look like broad face structure /
            lighting. The last ones look noisier — more speckled leftover detail than a clear face shape.

            **Whitening:** It scales the PCA axes so variances are more equal.
            That helps SVM so a few high-variance components don’t dominate.

            **Failure analysis:** Wrong guesses often have harsh lighting, angle, expression,
            or glasses that push the PCA weights away from that person’s usual look.

            **Why reduce dimensions?** High-dim pixel data is slow and easy to overfit.
            PCA keeps the main variance with fewer numbers.

            **PC1 vs PC2:** PC1 = biggest variance direction; PC2 = next biggest orthogonal direction.

            **What gets lost?** Fine / rare details that weren’t strong variance directions.

            **PCA for face recognition:** Project to eigenface weights, then classify (SVM here).

            **Why center first?** Otherwise PC1 can just chase the mean brightness instead of real face variation.
            """
        )
