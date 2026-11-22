"""Dynamic Laboratory Activities document library UI."""

from __future__ import annotations

import hashlib
import html

import streamlit as st

from components.document_viewer import render_document_viewer
from modules.document_manager import (
    DocumentInfo,
    document_count,
    get_document_by_name,
    list_documents,
    read_document_bytes,
    save_uploaded_document,
)

SORT_OPTIONS = {
    "Newest first": "modified_desc",
    "Oldest first": "modified_asc",
    "Name A–Z": "name_asc",
    "Name Z–A": "name_desc",
}


def render_document_library(
    search_query: str = "",
    *,
    show_upload: bool = True,
    compact_header: bool = False,
) -> None:
    """Render upload controls and a dynamic document grid from disk."""
    preview_name = st.session_state.get("preview_document")
    if preview_name:
        preview_doc = get_document_by_name(preview_name)
        if preview_doc is not None:
            render_document_viewer(preview_doc)
            return
        st.session_state.pop("preview_document", None)

    total_on_disk = document_count()

    header_right = (
        f"{total_on_disk} document{'s' if total_on_disk != 1 else ''}"
        if total_on_disk
        else "No documents"
    )

    if not compact_header:
        st.markdown(
            f"""
            <div class="vl-panel-header">
              <div class="vl-panel-title">
                <span>Laboratory Activities</span>
              </div>
              <span class="vl-badge">{header_right}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(
            """
            <p class="vl-section-sub" style="margin-top:-0.35rem;">
              Upload and manage laboratory documents. The library lists only files
              that exist in storage — never a predefined filename list.
            </p>
            """,
            unsafe_allow_html=True,
        )

    if show_upload:
        _render_upload_area()

    sort_col, meta_col = st.columns([2, 2], gap="medium")
    with sort_col:
        sort_label = st.selectbox(
            "Sort by",
            options=list(SORT_OPTIONS.keys()),
            index=0,
            key="doc_library_sort",
        )
    with meta_col:
        st.markdown(
            """
            <div class="vl-library-meta">
              Source: project <code>documents/</code> folder
            </div>
            """,
            unsafe_allow_html=True,
        )

    sort_by = SORT_OPTIONS[sort_label]
    documents = list_documents(search_query=search_query, sort_by=sort_by)

    if total_on_disk == 0:
        st.markdown(
            """
            <div class="vl-empty">
              <div class="vl-empty-title">No laboratory documents yet</div>
              <p>
                Use the upload area above to add one or more <strong>.docx</strong> files.
                Uploaded documents are stored locally and listed here automatically.
              </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    if not documents:
        st.markdown(
            """
            <div class="vl-empty">
              <div class="vl-empty-title">No matches</div>
              <p>No uploaded documents match your search. Clear the search field to see all files.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    st.caption(f"Displaying {len(documents)} of {total_on_disk} uploaded document(s).")

    left_col, right_col = st.columns(2, gap="medium")
    for index, document in enumerate(documents):
        column = left_col if index % 2 == 0 else right_col
        with column:
            _render_document_card(document)


def _render_upload_area() -> None:
    st.markdown(
        """
        <div class="vl-upload-panel">
          <div class="vl-upload-label">Upload laboratory documents (.docx)</div>
          <div class="vl-upload-hint">
            Multiple files supported. Existing files are never overwritten —
            duplicates are saved with a numeric suffix.
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    uploaded_files = st.file_uploader(
        "Choose DOCX files",
        type=["docx"],
        accept_multiple_files=True,
        key="lab_document_uploader",
        help="Select one or more .docx files, then click Save uploads.",
    )

    save_clicked = st.button(
        "Save uploads",
        key="lab_document_save",
        type="primary",
        use_container_width=False,
        disabled=not uploaded_files,
    )

    if not uploaded_files:
        return

    if not save_clicked:
        st.caption(f"{len(uploaded_files)} file(s) selected — click Save uploads to store them.")
        return

    successes = 0
    for uploaded in uploaded_files:
        if hasattr(uploaded, "seek"):
            try:
                uploaded.seek(0)
            except Exception:  # noqa: BLE001
                pass
        result = save_uploaded_document(uploaded, uploaded.name)
        if result.success:
            successes += 1
            st.success(result.message)
        else:
            st.error(f"`{result.original_name}` — {result.message}")

    if successes:
        st.session_state.pop("preview_document", None)
        st.rerun()


def _render_document_card(document: DocumentInfo) -> None:
    widget_key = hashlib.md5(document.filename.encode("utf-8")).hexdigest()[:12]

    st.markdown(
        f"""
        <div class="vl-doc-card">
          <div class="vl-doc-card-top">
            <div class="vl-doc-icon" aria-hidden="true">
              <svg width="22" height="22" viewBox="0 0 24 24" fill="none">
                <path d="M7 3.5h7.5L19 8v12.5a1 1 0 0 1-1 1H7a1 1 0 0 1-1-1V4.5a1 1 0 0 1 1-1Z"
                  stroke="#D0D0D0" stroke-width="1.5"/>
                <path d="M14.5 3.5V8H19" stroke="#D0D0D0" stroke-width="1.5"/>
                <path d="M9 12h6M9 15.5h6" stroke="#8A8A8A" stroke-width="1.4" stroke-linecap="round"/>
              </svg>
            </div>
            <div class="vl-doc-body">
              <div class="vl-doc-name">{html.escape(document.filename)}</div>
              <div class="vl-doc-meta">
                <span class="vl-chip">{html.escape(document.extension)}</span>
                <span>{html.escape(document.file_type)}</span>
                <span>·</span>
                <span>{html.escape(document.size_label)}</span>
                <span>·</span>
                <span>{html.escape(document.modified_label)}</span>
              </div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    action_left, action_right = st.columns(2)
    with action_left:
        try:
            data = read_document_bytes(document)
        except OSError:
            data = None
        if data is not None:
            st.download_button(
                label="Download",
                data=data,
                file_name=document.filename,
                mime=document.mime_type,
                key=f"download_{widget_key}",
                use_container_width=True,
            )
        else:
            st.button(
                "Download",
                key=f"download_fail_{widget_key}",
                disabled=True,
                use_container_width=True,
            )

    with action_right:
        if st.button(
            "View",
            key=f"view_{widget_key}",
            use_container_width=True,
            help="View this file from the documents/ folder",
        ):
            # Bind View to the exact basename stored under documents/.
            st.session_state.preview_document = document.filename
            for key in (
                "viewer_doc_name",
                "viewer_zoom",
                "viewer_zoom_relative",
                "viewer_mode",
                "viewer_build",
            ):
                st.session_state.pop(key, None)
            st.session_state.viewer_page = 0
            st.rerun()
