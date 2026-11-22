"""Dedicated in-app DOCX document viewer (PDF-backed HTML via st.iframe).

Why pages looked huge before:
  Fit Width used width:100% of the main panel, stretching 400pt PyMuPDF pages
  across ~800px+. Text became enormous. Continuous mode also stacked all 6
  converted pages into one long scroll.

Current behavior:
  100% zoom = comfortable READING_WIDTH_PX (520px), centered on a dark stage.
  Default = Fit Page + single-page view. Optional continuous scroll.
"""

from __future__ import annotations

import base64
import html
from pathlib import Path

import streamlit as st

from modules.document_manager import DocumentInfo, read_document_bytes
from modules.document_preview import (
    DEFAULT_ZOOM,
    MAX_ZOOM,
    MIN_ZOOM,
    PREVIEW_CACHE_DIR,
    READING_WIDTH_PX,
    ZOOM_STEP,
    clamp_zoom,
    display_width_px,
    ensure_preview_cache_dir,
    fit_page_zoom,
    fit_width_zoom,
    get_or_create_pdf_preview,
    get_page_geom,
    preview_cache_key,
    render_pdf_page_png,
)


def render_document_viewer(document: DocumentInfo) -> None:
    """Full-page viewer for one library DOCX. Does not modify the source file."""
    preview = get_or_create_pdf_preview(document)
    if not preview.success or preview.pdf_path is None:
        _render_header(document)
        _render_error_actions(document)
        st.error(preview.error or "Unable to generate document preview.")
        st.info(
            "The original DOCX was not changed. You can still download it, "
            "or try re-uploading the file."
        )
        return

    _init_viewer_state(document, preview.pdf_path, preview.page_count)

    page_index = max(0, min(preview.page_count - 1, int(st.session_state.viewer_page)))
    st.session_state.viewer_page = page_index
    zoom = clamp_zoom(float(st.session_state.viewer_zoom))
    st.session_state.viewer_zoom = zoom

    _render_header(document, preview.page_count)
    _render_toolbar(document, preview.pdf_path, page_index, preview.page_count, zoom)
    _render_page_stack_html(
        document,
        preview.pdf_path,
        preview.page_count,
        zoom,
        page_index,
    )


def _render_header(document: DocumentInfo, page_count: int | None = None) -> None:
    pages_note = (
        f'<span class="vl-viewer-dot">·</span><span>{page_count} preview pages</span>'
        if page_count
        else ""
    )
    # Always show the library-relative path so View is clearly the documents/ file.
    try:
        rel = document.path.resolve().relative_to(Path(__file__).resolve().parents[1])
        source_label = rel.as_posix()
    except Exception:  # noqa: BLE001
        source_label = f"documents/{document.filename}"

    st.markdown(
        f"""
        <div class="vl-viewer-header">
          <div class="vl-viewer-kicker">Document viewer · build 2026-11-21-g</div>
          <div class="vl-viewer-filename">{html.escape(document.filename)}</div>
          <div class="vl-viewer-meta">
            <span>Source: <code>{html.escape(source_label)}</code></span>
            <span class="vl-viewer-dot">·</span>
            <span>{html.escape(document.file_type)}</span>
            <span class="vl-viewer-dot">·</span>
            <span>{html.escape(document.size_label)}</span>
            <span class="vl-viewer-dot">·</span>
            <span>Modified {html.escape(document.modified_label)}</span>
            {pages_note}
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_error_actions(document: DocumentInfo) -> None:
    try:
        doc_bytes = read_document_bytes(document)
    except OSError:
        doc_bytes = None
    left, right = st.columns([3, 1])
    with left:
        if doc_bytes is not None:
            st.download_button(
                label="Download Original DOCX",
                data=doc_bytes,
                file_name=document.filename,
                mime=document.mime_type,
                key="viewer_download_original_docx",
                type="primary",
                use_container_width=True,
            )
    with right:
        if st.button("Close viewer", key="viewer_close_back", use_container_width=True):
            _clear_viewer_state()
            st.rerun()


def _init_viewer_state(document: DocumentInfo, pdf_path: Path, page_count: int) -> None:
    """Default to Fit Page + single-page so text is readable, not stretched."""
    current = st.session_state.get("viewer_doc_name")
    needs_reset = (
        current != document.filename
        or st.session_state.get("viewer_zoom") is None
        or st.session_state.get("viewer_build") != "g"
    )

    if needs_reset:
        st.session_state.viewer_doc_name = document.filename
        st.session_state.viewer_page = 0
        st.session_state.viewer_mode = "single"
        st.session_state.viewer_build = "g"
        try:
            geom = get_page_geom(pdf_path, 0)
            st.session_state.viewer_zoom = fit_page_zoom(
                geom.width_pts, geom.height_pts
            )
        except Exception:  # noqa: BLE001
            st.session_state.viewer_zoom = DEFAULT_ZOOM
        st.session_state.viewer_fit_mode = "page"
        st.session_state.viewer_zoom_relative = True

    st.session_state.viewer_page = max(
        0, min(page_count - 1, int(st.session_state.get("viewer_page", 0)))
    )
    st.session_state.viewer_zoom = clamp_zoom(
        float(st.session_state.get("viewer_zoom", DEFAULT_ZOOM))
    )
    if st.session_state.get("viewer_mode") not in {"single", "continuous"}:
        st.session_state.viewer_mode = "single"


def _clear_viewer_state() -> None:
    for key in (
        "preview_document",
        "viewer_doc_name",
        "viewer_page",
        "viewer_zoom",
        "viewer_fit_mode",
        "viewer_mode",
        "viewer_zoom_relative",
        "viewer_build",
    ):
        st.session_state.pop(key, None)


def _render_toolbar(
    document: DocumentInfo,
    pdf_path: Path,
    page_index: int,
    page_count: int,
    zoom: float,
) -> None:
    try:
        doc_bytes = read_document_bytes(document)
    except OSError:
        doc_bytes = None

    try:
        geom = get_page_geom(pdf_path, page_index)
        page_w, page_h = geom.width_pts, geom.height_pts
    except Exception:  # noqa: BLE001
        page_w, page_h = 612.0, 792.0

    st.markdown('<div class="vl-viewer-toolbar-sticky">', unsafe_allow_html=True)

    z_out, z_label, z_in, fit_w, fit_p = st.columns([1, 1.15, 1, 1.2, 1.2])
    with z_out:
        if st.button(
            "−",
            key="viewer_zoom_out",
            use_container_width=True,
            disabled=zoom <= MIN_ZOOM + 1e-6,
            help="Zoom out",
        ):
            st.session_state.viewer_zoom = clamp_zoom(zoom - ZOOM_STEP)
            st.session_state.viewer_fit_mode = "custom"
            st.rerun()
    with z_label:
        st.markdown(
            f'<div class="vl-viewer-toolbar-label">{int(round(zoom * 100))}%</div>',
            unsafe_allow_html=True,
        )
    with z_in:
        if st.button(
            "+",
            key="viewer_zoom_in",
            use_container_width=True,
            disabled=zoom >= MAX_ZOOM - 1e-6,
            help="Zoom in",
        ):
            st.session_state.viewer_zoom = clamp_zoom(zoom + ZOOM_STEP)
            st.session_state.viewer_fit_mode = "custom"
            st.rerun()
    with fit_w:
        if st.button("Fit width", key="viewer_fit_width", use_container_width=True):
            st.session_state.viewer_zoom = fit_width_zoom()
            st.session_state.viewer_fit_mode = "width"
            st.rerun()
    with fit_p:
        if st.button("Fit page", key="viewer_fit_page", use_container_width=True):
            st.session_state.viewer_zoom = fit_page_zoom(page_w, page_h)
            st.session_state.viewer_fit_mode = "page"
            st.rerun()

    prev_c, page_c, next_c, mode_c, dl_c, close_c = st.columns(
        [1, 1.2, 1, 1.4, 2.0, 1.3]
    )
    with prev_c:
        if st.button(
            "◀ Prev",
            key="viewer_prev_page",
            use_container_width=True,
            disabled=page_index <= 0,
        ):
            st.session_state.viewer_page = page_index - 1
            st.rerun()
    with page_c:
        st.markdown(
            f'<div class="vl-viewer-toolbar-label">{page_index + 1} / {page_count}</div>',
            unsafe_allow_html=True,
        )
    with next_c:
        if st.button(
            "Next ▶",
            key="viewer_next_page",
            use_container_width=True,
            disabled=page_index >= page_count - 1,
        ):
            st.session_state.viewer_page = page_index + 1
            st.rerun()
    with mode_c:
        mode = st.session_state.get("viewer_mode", "single")
        label = "All pages" if mode == "single" else "One page"
        if st.button(label, key="viewer_toggle_mode", use_container_width=True):
            st.session_state.viewer_mode = (
                "continuous" if mode == "single" else "single"
            )
            st.rerun()
    with dl_c:
        if doc_bytes is not None:
            st.download_button(
                label="Download Original DOCX",
                data=doc_bytes,
                file_name=document.filename,
                mime=document.mime_type,
                key="viewer_download_original_docx",
                use_container_width=True,
                help="Download the unmodified uploaded Word document",
            )
        else:
            st.button("Download Original DOCX", disabled=True, use_container_width=True)
    with close_c:
        if st.button("Close viewer", key="viewer_close_back", use_container_width=True):
            _clear_viewer_state()
            st.rerun()

    px = display_width_px(zoom)
    st.caption(
        f"Preview of the selected library file only (`documents/{document.filename}`). "
        f"100% ≈ {READING_WIDTH_PX}px · showing at {px}px · {page_count} pages. "
        "Original DOCX is never modified."
    )
    st.markdown("</div>", unsafe_allow_html=True)


def _render_page_stack_html(
    document: DocumentInfo,
    pdf_path: Path,
    page_count: int,
    zoom: float,
    focus_page: int,
) -> None:
    """Render page image(s) in st.iframe at a capped reading width."""
    zoom = clamp_zoom(zoom)
    width_px = display_width_px(zoom)
    mode = st.session_state.get("viewer_mode", "single")
    indices = range(page_count) if mode == "continuous" else [focus_page]
    pages_html: list[str] = []

    for index in indices:
        try:
            png = render_pdf_page_png(pdf_path, index)
            b64 = base64.b64encode(png).decode("ascii")
        except Exception as exc:  # noqa: BLE001
            pages_html.append(
                f'<div class="vl-doc-page-error">Could not render page {index + 1}: '
                f"{html.escape(str(exc))}</div>"
            )
            continue

        active = " is-active" if index == focus_page else ""
        pages_html.append(
            f"""
            <div class="vl-doc-page{active}" data-page="{index + 1}">
              <div class="vl-doc-page-label">Page {index + 1} of {page_count}</div>
              <img
                class="vl-doc-page-img"
                alt="Page {index + 1}"
                decoding="async"
                width="{width_px}"
                style="width:{width_px}px;max-width:100%;height:auto;"
                src="data:image/png;base64,{b64}"
              />
            </div>
            """
        )

    document_html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8"/>
<style>
  html, body {{
    margin: 0;
    padding: 0;
    background: #2B2B2B;
    color: #B0B0B0;
    font-family: "IBM Plex Sans", "Segoe UI", sans-serif;
  }}
  .vl-doc-stage {{
    background: #2B2B2B;
    box-sizing: border-box;
    padding: 16px 12px 20px;
    width: 100%;
    min-height: 100%;
  }}
  .vl-doc-stage-inner {{
    width: 100%;
    max-width: 100%;
    margin: 0 auto;
    box-sizing: border-box;
  }}
  .vl-doc-page {{
    width: 100%;
    margin: 0 0 18px 0;
    text-align: center;
    box-sizing: border-box;
  }}
  .vl-doc-page:last-child {{ margin-bottom: 0; }}
  .vl-doc-page-label {{
    font-size: 11px;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    margin-bottom: 8px;
    font-family: "IBM Plex Mono", monospace;
    color: #B0B0B0;
  }}
  .vl-doc-page-img {{
    display: block;
    margin: 0 auto;
    background: #FFFFFF;
    border: 1px solid #C8C8C8;
    box-shadow: 0 12px 28px rgba(0,0,0,0.35);
    height: auto !important;
    object-fit: contain;
  }}
  .vl-doc-page.is-active .vl-doc-page-img {{
    outline: 1px solid #8E8E8E;
  }}
  .vl-doc-page-error {{
    color: #F0C0C0;
    padding: 12px;
    text-align: center;
  }}
</style>
</head>
<body>
  <div class="vl-doc-stage" data-zoom="{zoom:.4f}" data-width-px="{width_px}" data-mode="{html.escape(mode)}">
    <div class="vl-doc-stage-inner">
      {"".join(pages_html)}
    </div>
  </div>
</body>
</html>
"""
    ensure_preview_cache_dir()
    html_path = PREVIEW_CACHE_DIR / f"{preview_cache_key(document)}_view.html"
    html_path.write_text(document_html, encoding="utf-8")
    # Single page needs less iframe chrome; continuous keeps scroll room.
    iframe_h = 700 if mode == "single" else 780
    st.iframe(html_path, width="stretch", height=iframe_h)
