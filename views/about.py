"""About Project view."""

from __future__ import annotations

import streamlit as st


def render_about() -> None:
    """Render project overview, objectives, stack, and purpose."""
    st.markdown(
        '<h2 class="vl-section-title">About Project</h2>',
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <p class="vl-section-sub">
          VisionLab is an academic Computer Vision Laboratory platform for CSST106.
        </p>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="vl-about-grid">
          <div class="vl-about-item">
            <h4>Project Overview</h4>
            <p>
              VisionLab provides a structured environment for exploring computer vision
              concepts through laboratory instruction documents and interactive experiment
              workspaces.
            </p>
          </div>
          <div class="vl-about-item">
            <h4>Application Purpose</h4>
            <p>
              Support laboratory demonstrations and student practice by separating
              document-based activities from executable experiment modules.
            </p>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("#### Objectives")
    st.markdown(
        """
        - Provide a clear, professional interface for computer vision laboratory work.
        - Centralize official laboratory experiment documents for download and reference.
        - Offer modular interactive experiments that can be implemented and validated one at a time.
        - Allow independent media upload and preview through the Input Sandbox.
        - Keep algorithms honest: unimplemented modules remain explicit placeholders.
        """
    )

    st.markdown("#### Technology Stack")
    cols = st.columns(5)
    stack = ["Python", "Streamlit", "OpenCV", "NumPy", "GitHub"]
    for col, item in zip(cols, stack):
        with col:
            st.markdown(
                f"""
                <div class="vl-about-item" style="text-align:center;">
                  <h4 style="margin:0;">{item}</h4>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("#### Architecture Notes")
    st.markdown(
        """
        VisionLab keeps **Laboratory Activities** (document library) and
        **Interactive Experiments** (executable modules) as separate concerns.
        Shared UI lives in `components/`, experiment descriptors live in `modules/`,
        and page-level layouts live in `views/`.
        """
    )
