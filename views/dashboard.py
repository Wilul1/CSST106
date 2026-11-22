"""Dashboard view: compact hero + laboratory document library."""

from __future__ import annotations

import streamlit as st

from components.document_card import render_document_library
from components.hero import render_hero


def render_dashboard(search_query: str = "") -> None:
    """Render the main dashboard composition."""
    render_hero()
    render_document_library(search_query=search_query, show_upload=True)
    _render_status_footer()


def _render_status_footer() -> None:
    st.markdown(
        """
        <div class="vl-footer-bar">
          <span>VisionLab</span>
          <span>Computer Vision · Image Processing · Machine Learning</span>
          <span class="vl-dots">
            <span class="vl-dot active"></span>
            <span class="vl-dot"></span>
            <span class="vl-dot"></span>
            <span class="vl-dot"></span>
          </span>
        </div>
        """,
        unsafe_allow_html=True,
    )
