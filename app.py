"""
VisionLab — Computer Vision Laboratory Web Application

Entry point for the Streamlit application.
"""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from components.header import render_header
from components.sidebar import render_sidebar
from components.styles import inject_global_styles
from views.about import render_about
from views.dashboard import render_dashboard
from views.input_sandbox import render_input_sandbox
from views.interactive_experiments import render_interactive_experiments
from views.laboratory_activities import render_laboratory_activities

def main() -> None:
    st.set_page_config(
        page_title="VisionLab · Computer Vision Laboratory",
        page_icon="◎",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    if "theme_mode" not in st.session_state:
        st.session_state.theme_mode = "dark"

    inject_global_styles(theme=st.session_state.theme_mode)
    current_page = render_sidebar()

    viewing_document = bool(st.session_state.get("preview_document"))
    show_search = current_page in {"dashboard", "laboratory"} and not viewing_document
    search_query = render_header(show_search=show_search)

    if current_page == "dashboard":
        render_dashboard(search_query=search_query)
    elif current_page == "laboratory":
        render_laboratory_activities(search_query=search_query)
    elif current_page == "experiments":
        render_interactive_experiments()
    elif current_page == "sandbox":
        render_input_sandbox()
    elif current_page == "about":
        render_about()
    else:
        st.error(f"Unknown page: {current_page}")
        st.session_state.current_page = "dashboard"
        st.rerun()


if __name__ == "__main__":
    main()
