"""
CSST106 · Laboratory Exercise No. 5 — PCA / Eigenfaces

Standalone activity source for VisionLab.
Uses scikit-learn LFW people (min 70 images/person) when available.
Falls back to a small synthetic dataset if LFW cannot be downloaded.

Run from the project root:

    python sourcecode/lab05_pca/lab05_pca.py
"""

from __future__ import annotations

import time
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from sklearn.decomposition import PCA
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split
from sklearn.svm import SVC

LAB_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = LAB_DIR / "outputs"
PROJECT_ROOT = LAB_DIR.parents[1]
DATA_CACHE = PROJECT_ROOT / "outputs" / "datasets"


def load_faces():
    """Load LFW people; fall back to synthetic faces if download fails."""
    try:
        from sklearn.datasets import fetch_lfw_people

        print("Downloading / loading LFW dataset (may take a moment)...")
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
            "h": lfw.images.shape[1],
            "w": lfw.images.shape[2],
            "source": "LFW",
        }
    except Exception as exc:  # noqa: BLE001
        print(f"LFW unavailable ({exc}). Using synthetic face-like data instead.")
        rng = np.random.default_rng(42)
        h, w = 50, 37
        n_classes = 5
        per_class = 80
        images = []
        labels = []
        names = [f"Person_{i}" for i in range(n_classes)]
        for c in range(n_classes):
            base = rng.normal(0.45 + 0.05 * c, 0.08, size=(h, w))
            for _ in range(per_class):
                face = np.clip(base + rng.normal(0, 0.05, size=(h, w)), 0, 1)
                # Simple “features”: eyes / mouth blobs vary by class
                face[12:16, 8:14] += 0.15 + 0.02 * c
                face[12:16, 22:28] += 0.15 + 0.02 * c
                face[30:34, 14:24] += 0.1
                images.append(np.clip(face, 0, 1))
                labels.append(c)
        images = np.asarray(images, dtype=np.float32)
        X = images.reshape(len(images), -1)
        y = np.asarray(labels)
        return {
            "X": X,
            "y": y,
            "images": images,
            "target_names": np.asarray(names),
            "h": h,
            "w": w,
            "source": "synthetic",
        }


def plot_gallery(images, titles, h, w, out_path: Path, n_row=3, n_col=4):
    fig = plt.figure(figsize=(1.8 * n_col, 2.4 * n_row))
    plt.subplots_adjust(bottom=0, left=0.01, right=0.99, top=0.90, hspace=0.35)
    for i in range(n_row * n_col):
        plt.subplot(n_row, n_col, i + 1)
        plt.imshow(images[i].reshape((h, w)), cmap=plt.cm.gray)
        plt.title(titles[i], size=10)
        plt.xticks(())
        plt.yticks(())
    fig.savefig(out_path, dpi=120, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    print("=== Lab 05 · PCA / Eigenfaces ===")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    data = load_faces()
    X, y = data["X"], data["y"]
    h, w = data["h"], data["w"]
    target_names = data["target_names"]
    n_classes = target_names.shape[0]
    n_samples, n_features = X.shape
    print(f"Source: {data['source']}")
    print(f"n_samples={n_samples}, n_features={n_features} ({h}x{w}), n_classes={n_classes}")

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    n_components = min(150, X_train.shape[0] - 1, X_train.shape[1])
    print(f"Extracting top {n_components} eigenfaces from {X_train.shape[0]} faces...")
    t0 = time.time()
    pca = PCA(n_components=n_components, svd_solver="randomized", whiten=True)
    pca.fit(X_train)
    print(f"Done in {time.time() - t0:.3f}s")

    X_train_pca = pca.transform(X_train)
    X_test_pca = pca.transform(X_test)

    eigenfaces = pca.components_.reshape((n_components, h, w))
    titles = [f"eigenface {i}" for i in range(12)]
    plot_gallery(eigenfaces, titles, h, w, OUTPUT_DIR / "01_eigenfaces_top12.png")

    # Last 3 components for comparison in the report
    last = eigenfaces[-3:]
    plot_gallery(
        last,
        [f"eigenface {n_components - 3 + i}" for i in range(3)],
        h,
        w,
        OUTPUT_DIR / "02_eigenfaces_last3.png",
        n_row=1,
        n_col=3,
    )

    # Cumulative explained variance
    cum = np.cumsum(pca.explained_variance_ratio_)
    n90 = int(np.searchsorted(cum, 0.90) + 1)
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(np.arange(1, len(cum) + 1), cum, color="steelblue")
    ax.axhline(0.90, color="crimson", linestyle="--", label="90% variance")
    ax.axvline(n90, color="gray", linestyle=":", label=f"{n90} components")
    ax.set_xlabel("Number of components")
    ax.set_ylabel("Cumulative explained variance")
    ax.set_title("PCA cumulative explained variance")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "03_cumulative_variance.png", dpi=120)
    plt.close(fig)
    print(f"Components needed for ~90% variance: {n90}")

    print("Fitting SVM on PCA features...")
    t0 = time.time()
    clf = SVC(kernel="rbf", class_weight="balanced")
    clf.fit(X_train_pca, y_train)
    print(f"Done in {time.time() - t0:.3f}s")
    y_pred = clf.predict(X_test_pca)
    report = classification_report(y_test, y_pred, target_names=target_names, zero_division=0)
    print(report)
    (OUTPUT_DIR / "04_classification_report.txt").write_text(report, encoding="utf-8")

    # Failure examples
    wrong = np.where(y_pred != y_test)[0]
    if len(wrong) > 0:
        idxs = wrong[:6]
        imgs = X_test[idxs]
        titles_fail = [
            f"true={target_names[y_test[i]].split()[-1]}\npred={target_names[y_pred[i]].split()[-1]}"
            for i in idxs
        ]
        n = len(idxs)
        plot_gallery(
            imgs,
            titles_fail,
            h,
            w,
            OUTPUT_DIR / "05_misclassified_examples.png",
            n_row=2,
            n_col=min(3, n),
        )
    else:
        print("No misclassifications on this split (lucky!).")

    # Save a few original sample faces
    sample_idx = np.linspace(0, len(data["images"]) - 1, 8, dtype=int)
    plot_gallery(
        data["images"][sample_idx],
        [target_names[y[i]] for i in sample_idx],
        h,
        w,
        OUTPUT_DIR / "00_sample_faces.png",
        n_row=2,
        n_col=4,
    )

    meta = (
        f"source={data['source']}\n"
        f"n_samples={n_samples}\n"
        f"n_features={n_features}\n"
        f"n_classes={n_classes}\n"
        f"n_components={n_components}\n"
        f"components_for_90pct_variance={n90}\n"
    )
    (OUTPUT_DIR / "06_run_summary.txt").write_text(meta, encoding="utf-8")
    print(f"Outputs saved to {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
