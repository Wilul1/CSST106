"""Persistent left sidebar navigation for VisionLab."""

from __future__ import annotations

from pathlib import Path

import streamlit as st

NAV_ITEMS: tuple[tuple[str, str, str], ...] = (
    ("dashboard", "Dashboard", "⌂"),
    ("laboratory", "Laboratory Activities", "☰"),
    ("experiments", "Interactive Experiments", "◉"),
    ("sandbox", "Input Sandbox", "▢"),
    ("about", "About Project", "ⓘ"),
)

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"
LOGO_PATH = ASSETS_DIR / "logo.svg"


def render_sidebar() -> str:
    """Render a full-height flex sidebar. Returns selected page key."""
    if "current_page" not in st.session_state:
        st.session_state.current_page = "dashboard"

    with st.sidebar:
        if LOGO_PATH.is_file():
            logo_svg = LOGO_PATH.read_text(encoding="utf-8")
            logo_html = f'<div class="vl-logo">{logo_svg}</div>'
        else:
            logo_html = (
                '<div class="vl-logo">'
                '<svg width="22" height="22" viewBox="0 0 24 24" fill="none">'
                '<circle cx="12" cy="12" r="7" stroke="#E8E8E8" stroke-width="1.5"/>'
                '<circle cx="12" cy="12" r="3" fill="#F5F5F5"/>'
                "</svg></div>"
            )

        st.markdown(
            f"""
            <div class="vl-brand">
              {logo_html}
              <div class="vl-brand-text">
                <div class="vl-brand-title">VisionLab</div>
                <div class="vl-brand-subtitle">Computer Vision Laboratory</div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="vl-nav-section"><div class="vl-nav-label">Navigation</div></div>',
            unsafe_allow_html=True,
        )

        for index, (key, label, icon) in enumerate(NAV_ITEMS):
            is_active = st.session_state.current_page == key
            clicked = st.button(
                f"{icon}   {label}",
                key=f"nav_{key}",
                use_container_width=True,
                type="primary" if is_active else "secondary",
            )
            if clicked and not is_active:
                st.session_state.current_page = key
                if key != "laboratory":
                    st.session_state.pop("preview_document", None)
                if key != "experiments":
                    st.session_state.pop("active_experiment", None)
                st.rerun()

            # Explicit spacer between nav items — do not rely on flex gap alone.
            if index < len(NAV_ITEMS) - 1:
                st.markdown(
                    '<div class="vl-nav-spacer" aria-hidden="true"></div>',
                    unsafe_allow_html=True,
                )

        st.markdown(
            '<div class="vl-sidebar-grow" aria-hidden="true"></div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div class="vl-sidebar-focus">
              <div class="vl-side-card">
                <div class="vl-side-card-kicker">Focus</div>
                <div class="vl-side-card-title">See. Process. Analyze.</div>
                <div class="vl-side-card-copy">Document library and interactive experiments stay independent.</div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div class="vl-side-footer">
              VisionLab v1.0.0<br/>
              LSPU · Computer Science
            </div>
            """,
            unsafe_allow_html=True,
        )

    return st.session_state.current_page
