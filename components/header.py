"""Top header with search and appearance control."""

from __future__ import annotations

import streamlit as st


def render_header(show_search: bool = True) -> str:
    """Render top bar. Returns current search query string."""
    if "theme_mode" not in st.session_state:
        st.session_state.theme_mode = "dark"
    if "search_query" not in st.session_state:
        st.session_state.search_query = ""

    left, right = st.columns([6, 1])

    query = st.session_state.search_query
    with left:
        if show_search:
            query = st.text_input(
                "Search laboratory activities",
                value=st.session_state.search_query,
                placeholder="Search laboratory activities...",
                label_visibility="collapsed",
                key="header_search_input",
            )
            st.session_state.search_query = query
        else:
            st.markdown(
                '<div style="color:var(--vl-text-soft);font-size:0.85rem;">VisionLab workspace</div>',
                unsafe_allow_html=True,
            )

    with right:
        toggle_label = "☀" if st.session_state.theme_mode == "dark" else "☾"
        if st.button(toggle_label, key="theme_toggle", help="Toggle appearance"):
            st.session_state.theme_mode = (
                "light" if st.session_state.theme_mode == "dark" else "dark"
            )
            st.rerun()

    return query.strip()
