"""Interactive Experiments hub and per-module workspaces."""

from __future__ import annotations

import streamlit as st

from components.experiment_placeholder import render_experiment_placeholder
from modules import (
    edge_detection,
    get_experiment,
    histogram,
    image_processing,
    list_experiments,
    pca,
    segmentation,
    surf,
    yolov8,
)


def render_interactive_experiments() -> None:
    """Render experiment catalog or a selected experiment workspace."""
    active_id = st.session_state.get("active_experiment")

    if active_id:
        spec = get_experiment(active_id)
        if spec is None:
            st.warning("Unknown experiment module.")
            if st.button("Back to experiments"):
                st.session_state.pop("active_experiment", None)
                st.rerun()
            return

        if st.button("← Back to Interactive Experiments", key="back_to_exp_hub"):
            st.session_state.pop("active_experiment", None)
            st.rerun()

        if active_id == "image_processing":
            image_processing.render()
        elif active_id == "edge_detection":
            edge_detection.render()
        elif active_id == "histogram":
            histogram.render()
        elif active_id == "surf":
            surf.render()
        elif active_id == "pca":
            pca.render()
        elif active_id == "yolov8":
            yolov8.render()
        elif active_id == "segmentation":
            segmentation.render()
        else:
            render_experiment_placeholder(spec)
        return

    st.markdown(
        '<h2 class="vl-section-title">Interactive Experiments</h2>',
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <p class="vl-section-sub">
          Execute computer vision laboratory activities with real OpenCV processing.
          Labs 1–7 are runnable (Image, Edges, Histogram, SURF, PCA, YOLO, Segmentation).
        </p>
        """,
        unsafe_allow_html=True,
    )

    experiments = list_experiments()
    ready = [s for s in experiments if s.status == "implemented"]
    if ready:
        labels = ", ".join(s.short_label for s in ready)
        st.success(f"{len(ready)} laborator{'ies' if len(ready) != 1 else 'y'} ready: {labels}.")

    columns = st.columns(2, gap="medium")
    for index, spec in enumerate(experiments):
        column = columns[index % 2]
        with column:
            status = spec.status.upper()
            st.markdown(
                f"""
                <div class="vl-exp-card">
                  <h4>{spec.short_label}</h4>
                  <p>{spec.description}</p>
                  <p style="margin-top:0.65rem;font-size:0.75rem;color:var(--vl-text-soft);">
                    Status: {status} · Topic: {spec.topic or spec.title}
                  </p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            label = (
                "▶ Run laboratory activity"
                if spec.status == "implemented"
                else "Open placeholder"
            )
            if st.button(
                label,
                key=f"open_exp_{spec.module_id}",
                use_container_width=True,
                type="primary" if spec.status == "implemented" else "secondary",
            ):
                st.session_state.active_experiment = spec.module_id
                st.rerun()
