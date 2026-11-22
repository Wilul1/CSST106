"""Shared placeholder layout for pending interactive experiments."""

from __future__ import annotations

import streamlit as st

from modules.base import ExperimentSpec


def render_experiment_placeholder(spec: ExperimentSpec) -> None:
    """Render a professional pending-implementation workspace for one experiment."""
    st.markdown(f'<h2 class="vl-section-title">{spec.title}</h2>', unsafe_allow_html=True)
    st.markdown(
        f'<p class="vl-section-sub">{spec.description}</p>',
        unsafe_allow_html=True,
    )

    st.info(
        "Implementation pending. Algorithm execution will be added after the "
        "laboratory instructions are reviewed. No synthetic results are shown."
    )

    st.markdown(
        """
        <div class="vl-placeholder-box">
          <div class="vl-placeholder-label">Input</div>
          Upload and parameter controls will appear here once this experiment is implemented.
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div class="vl-placeholder-box">
          <div class="vl-placeholder-label">Processing</div>
          Computer vision processing steps will run here. Not yet connected.
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div class="vl-placeholder-box">
          <div class="vl-placeholder-label">Output</div>
          Processed images, metrics, and exports will be displayed here after implementation.
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.expander("Module status", expanded=False):
        st.write(
            {
                "module_id": spec.module_id,
                "status": spec.status,
                "topic": spec.topic,
            }
        )
