"""Independent media upload and preview workspace."""

from __future__ import annotations

import streamlit as st

from utils.media import (
    accept_type_list,
    is_allowed_upload,
    is_image,
    is_video,
)


def render_input_sandbox() -> None:
    """Render the Input Sandbox page."""
    st.markdown(
        '<h2 class="vl-section-title">Input Sandbox</h2>',
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <p class="vl-section-sub">
          Upload and preview images or videos independently from experiment modules.
          Supported types: JPG, JPEG, PNG, BMP, MP4, AVI, MOV.
        </p>
        """,
        unsafe_allow_html=True,
    )

    uploaded = st.file_uploader(
        "Upload media",
        type=accept_type_list(),
        accept_multiple_files=True,
        help="Files stay in this sandbox session and are not sent to experiment modules.",
    )

    if not uploaded:
        st.markdown(
            """
            <div class="vl-empty">
              No media uploaded yet. Choose one or more supported image or video files
              to preview them here.
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    st.success(f"{len(uploaded)} file(s) ready for preview.")

    for file in uploaded:
        name = file.name
        st.markdown(f"##### {name}")

        if not is_allowed_upload(name):
            st.error(f"Unsupported file type: `{name}`")
            continue

        meta_cols = st.columns(3)
        meta_cols[0].metric("Size", _format_size(file.size))
        meta_cols[1].metric("Type", name.rsplit(".", 1)[-1].upper())
        meta_cols[2].metric("Category", "Image" if is_image(name) else "Video")

        try:
            if is_image(name):
                st.image(file, caption=name, use_container_width=True)
            elif is_video(name):
                st.video(file)
            else:
                st.warning("File passed extension checks but has no preview handler.")
        except Exception as exc:  # noqa: BLE001 - show user-facing preview failure
            st.error(f"Unable to preview `{name}`: {exc}")

        st.markdown("---")


def _format_size(num_bytes: int) -> str:
    size = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            if unit == "B":
                return f"{int(size)} {unit}"
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{num_bytes} B"
