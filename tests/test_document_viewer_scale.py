"""Focused regression tests for document viewer scale/zoom behavior."""

from __future__ import annotations

import re
from pathlib import Path

from modules.document_manager import list_documents
from modules.document_preview import (
    PREVIEW_CACHE_DIR,
    READING_WIDTH_PX,
    _word_available,
    display_width_px,
    fit_page_zoom,
    fit_width_zoom,
    get_or_create_pdf_preview,
    get_page_geom,
    invalidate_preview,
    render_pdf_page_png,
)
from streamlit.testing.v1 import AppTest


def test_lab01_word_like_preview() -> None:
    docs = list_documents()
    assert docs, "Lab document missing from documents/"
    doc = next(d for d in docs if "Experiment_01" in d.filename)
    before = doc.path.read_bytes()
    before_mtime = doc.path.stat().st_mtime_ns

    invalidate_preview(doc)
    preview = get_or_create_pdf_preview(doc)
    assert preview.success, preview.error
    assert preview.page_count >= 2

    geom = get_page_geom(preview.pdf_path, 0)
    # Word/A4-ish page, not the old 400x600 PyMuPDF page.
    assert geom.width_pts >= 500
    assert geom.height_pts >= 700

    fw = fit_width_zoom()
    fp = fit_page_zoom(geom.width_pts, geom.height_pts)
    assert fw >= 1.0
    assert fp <= 1.0
    assert display_width_px(1.0) == READING_WIDTH_PX

    png = render_pdf_page_png(preview.pdf_path, 0, target_width_px=1400)
    assert png.startswith(b"\x89PNG")

    # Conversion must never rewrite the source DOCX.
    assert doc.path.read_bytes() == before
    assert doc.path.stat().st_mtime_ns == before_mtime
    assert _word_available()


def _viewer_html() -> str:
    candidates = sorted(
        PREVIEW_CACHE_DIR.glob("*_view.html"),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    assert candidates, "expected viewer HTML sidecar"
    return candidates[0].read_text(encoding="utf-8")


def test_viewer_defaults_readable_single_page() -> None:
    app_path = str(Path(__file__).resolve().parents[1] / "app.py")
    at = AppTest.from_file(app_path, default_timeout=120)
    at.run()
    [b for b in at.button if b.key == "nav_laboratory"][0].click().run()
    [b for b in at.button if b.key and str(b.key).startswith("view_")][0].click().run()
    assert not at.exception

    md = " ".join(str(getattr(m, "value", "")) for m in at.markdown)
    assert "build 2026-11-21-f" in md

    html_val = _viewer_html()
    assert 'data-mode="single"' in html_val
    assert html_val.count("data:image/png;base64,") == 1
    width_match = re.search(r'data-width-px="(\d+)"', html_val)
    assert width_match
    assert int(width_match.group(1)) <= READING_WIDTH_PX

    [b for b in at.button if b.key == "viewer_close_back"][0].click().run()
    assert any(b.key and str(b.key).startswith("view_") for b in at.button)


if __name__ == "__main__":
    test_lab01_word_like_preview()
    test_viewer_defaults_readable_single_page()
    print("VIEWER_SCALE_REGRESSION_PASS")
