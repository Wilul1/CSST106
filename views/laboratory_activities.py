"""Dedicated Laboratory Activities document library view."""

from __future__ import annotations

import streamlit as st

from components.document_card import render_document_library


def render_laboratory_activities(search_query: str = "") -> None:
    """Render the laboratory document library, or the dedicated viewer when open."""
    viewing = bool(st.session_state.get("preview_document"))

    if not viewing:
        st.markdown(
            '<h2 class="vl-section-title">Laboratory Activities</h2>',
            unsafe_allow_html=True,
        )
        st.markdown(
            """
            <p class="vl-section-sub">
              Dynamic document library for laboratory instructions and reports.
              Upload DOCX files here — they are stored locally and listed automatically.
              This area is separate from Interactive Experiments.
            </p>
            """,
            unsafe_allow_html=True,
        )

    render_document_library(
        search_query=search_query,
        show_upload=not viewing,
        compact_header=True,
    )
