"""Safe DOCX → PDF preview generation with on-disk caching.

Uses PyMuPDF so conversion does not require Microsoft Word or LibreOffice.
Original uploaded DOCX files are never modified.

Zoom semantics (viewer):
  1.0 (100%) = comfortable reading width (READING_WIDTH_PX), NOT full panel stretch.
  Fit Width expands toward the stage width (can exceed 100%).
  Fit Page shrinks so one full page fits the stage height.
"""

from __future__ import annotations

import hashlib
import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

import pymupdf

from modules.document_manager import DocumentInfo, get_documents_dir

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PREVIEW_CACHE_DIR = PROJECT_ROOT / "outputs" / "previews"

# Comfortable on-screen page width at 100% zoom (avoids huge text).
# Comfortable on-screen width for letter/A4 pages (~595–612pt).
READING_WIDTH_PX = 640
STAGE_WIDTH_ESTIMATE_PX = 720
STAGE_HEIGHT_PX = 780
RENDER_TARGET_WIDTH_PX = 1400  # raster width for crisp browser downscaling
MIN_ZOOM = 0.25
MAX_ZOOM = 3.0
ZOOM_STEP = 0.1
DEFAULT_ZOOM = 0.95


@dataclass(frozen=True)
class PreviewResult:
    """Outcome of building or loading a PDF preview."""

    success: bool
    pdf_path: Path | None = None
    page_count: int = 0
    cache_key: str = ""
    error: str | None = None
    from_cache: bool = False


@dataclass(frozen=True)
class PageGeom:
    width_pts: float
    height_pts: float

    @property
    def aspect(self) -> float:
        if self.width_pts <= 0:
            return 1.0
        return self.height_pts / self.width_pts


def ensure_preview_cache_dir() -> Path:
    PREVIEW_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    return PREVIEW_CACHE_DIR


def _resolved_under_documents(path: Path, documents_dir: Path) -> Path:
    """Resolve path and require it to live inside the documents library."""
    documents_root = documents_dir.resolve()
    resolved = path.resolve()
    try:
        resolved.relative_to(documents_root)
    except ValueError as exc:
        raise PermissionError(
            "Preview refused: file is outside the documents library."
        ) from exc
    if not resolved.is_file():
        raise FileNotFoundError(f"Document not found: {resolved.name}")
    if resolved.suffix.lower() != ".docx":
        raise ValueError("Only .docx documents can be previewed.")
    return resolved


def preview_cache_key(document: DocumentInfo) -> str:
    """Stable cache identity from basename + size + mtime (not raw path)."""
    safe_name = re.sub(r"[^A-Za-z0-9._-]+", "_", document.filename)
    try:
        stat = document.path.stat()
        stamp = f"{stat.st_size}:{stat.st_mtime_ns}"
    except OSError:
        stamp = "missing"
    # Bump the cache namespace when conversion behavior changes so older,
    # low-fidelity previews are never reused after a converter upgrade.
    digest = hashlib.sha256(f"docx-preview-v2|{safe_name}|{stamp}".encode("utf-8")).hexdigest()[:20]
    return f"{safe_name[:48]}_{digest}"


def pdf_cache_path(cache_key: str) -> Path:
    return ensure_preview_cache_dir() / f"{cache_key}.pdf"


def invalidate_preview(document: DocumentInfo) -> None:
    """Remove cached PDF for a document if present."""
    path = pdf_cache_path(preview_cache_key(document))
    if path.is_file():
        path.unlink(missing_ok=True)


def get_or_create_pdf_preview(
    document: DocumentInfo,
    *,
    documents_dir: Path | None = None,
) -> PreviewResult:
    """Convert DOCX to a cached PDF preview without touching the original file."""
    library = get_documents_dir(documents_dir)
    try:
        source = _resolved_under_documents(document.path, library)
    except (PermissionError, FileNotFoundError, ValueError) as exc:
        return PreviewResult(success=False, error=str(exc))

    try:
        live = DocumentInfo(
            filename=source.name,
            path=source,
            size_bytes=source.stat().st_size,
            modified_at=document.modified_at,
        )
    except OSError as exc:
        return PreviewResult(success=False, error=f"Could not read document: {exc}")

    key = preview_cache_key(live)
    cached = pdf_cache_path(key)

    if cached.is_file() and cached.stat().st_size > 0:
        try:
            with pymupdf.open(cached) as pdf:
                pages = pdf.page_count
                # Reject low-fidelity PyMuPDF letterbox pages when Word can rebuild.
                page0 = pdf[0].rect if pages > 0 else None
                looks_like_pymupdf_fallback = (
                    page0 is not None
                    and abs(float(page0.width) - 400.0) < 1.0
                    and abs(float(page0.height) - 600.0) < 1.0
                    and _word_available()
                )
            if pages > 0 and not looks_like_pymupdf_fallback:
                return PreviewResult(
                    success=True,
                    pdf_path=cached,
                    page_count=pages,
                    cache_key=key,
                    from_cache=True,
                )
            if looks_like_pymupdf_fallback:
                cached.unlink(missing_ok=True)
        except Exception:  # noqa: BLE001
            cached.unlink(missing_ok=True)

    try:
        _convert_docx_to_pdf(source, cached)
        with pymupdf.open(cached) as pdf:
            pages = pdf.page_count
        if pages <= 0:
            cached.unlink(missing_ok=True)
            return PreviewResult(
                success=False,
                cache_key=key,
                error="Converted PDF has no pages.",
            )
        return PreviewResult(
            success=True,
            pdf_path=cached,
            page_count=pages,
            cache_key=key,
            from_cache=False,
        )
    except Exception as exc:  # noqa: BLE001
        cached.unlink(missing_ok=True)
        return PreviewResult(
            success=False,
            cache_key=key,
            error=f"DOCX preview conversion failed: {exc}",
        )


def _word_available() -> bool:
    try:
        import win32com.client  # noqa: F401
        return True
    except Exception:  # noqa: BLE001
        return False


def _convert_docx_to_pdf_with_word(source: Path, dest_pdf: Path) -> None:
    """High-fidelity DOCX→PDF using installed Microsoft Word (layout-accurate)."""
    import win32com.client  # type: ignore

    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    doc = None
    try:
        doc = word.Documents.Open(str(source.resolve()), ReadOnly=True)
        # 17 = wdFormatPDF
        dest_pdf.parent.mkdir(parents=True, exist_ok=True)
        tmp = dest_pdf.with_suffix(".pdf.tmp")
        if tmp.exists():
            tmp.unlink()
        doc.SaveAs(str(tmp.resolve()), FileFormat=17)
        tmp.replace(dest_pdf)
    finally:
        if doc is not None:
            doc.Close(False)
        word.Quit()


def _convert_docx_to_pdf_with_pymupdf(source: Path, dest_pdf: Path) -> None:
    """Fallback converter when Word is unavailable (lower layout fidelity)."""
    with pymupdf.open(source) as docx_doc:
        pdf_bytes = docx_doc.convert_to_pdf()
    if not pdf_bytes:
        raise RuntimeError("PyMuPDF conversion produced an empty PDF.")
    tmp = dest_pdf.with_suffix(".pdf.tmp")
    tmp.write_bytes(pdf_bytes)
    tmp.replace(dest_pdf)


def _libreoffice_available() -> bool:
    """Return whether LibreOffice's headless converter is installed."""
    return shutil.which("soffice") is not None or shutil.which("libreoffice") is not None


def _convert_docx_to_pdf_with_libreoffice(source: Path, dest_pdf: Path) -> None:
    """Convert DOCX with LibreOffice to preserve Word-like layout on Linux."""
    executable = shutil.which("soffice") or shutil.which("libreoffice")
    if executable is None:
        raise RuntimeError("LibreOffice is not installed.")

    # Isolate the temporary LibreOffice profile to avoid lock collisions
    # between concurrent Streamlit sessions.
    with tempfile.TemporaryDirectory(prefix="visionlab-lo-") as temp_root:
        temp_dir = Path(temp_root)
        output_dir = temp_dir / "output"
        profile_dir = temp_dir / "profile"
        output_dir.mkdir()
        profile_dir.mkdir()
        command = [
            executable,
            f"-env:UserInstallation={profile_dir.as_uri()}",
            "--headless",
            "--convert-to",
            "pdf",
            "--outdir",
            str(output_dir),
            str(source.resolve()),
        ]
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
        )
        generated_pdf = output_dir / f"{source.stem}.pdf"
        if result.returncode != 0 or not generated_pdf.is_file():
            details = (result.stderr or result.stdout or "No converter output").strip()
            raise RuntimeError(f"LibreOffice DOCX conversion failed: {details}")

        dest_pdf.parent.mkdir(parents=True, exist_ok=True)
        temporary_pdf = dest_pdf.with_suffix(".pdf.tmp")
        temporary_pdf.write_bytes(generated_pdf.read_bytes())
        temporary_pdf.replace(dest_pdf)


def _convert_docx_to_pdf(source: Path, dest_pdf: Path) -> None:
    """Prefer Word, then LibreOffice, and use PyMuPDF only as last resort."""
    if _word_available():
        try:
            _convert_docx_to_pdf_with_word(source, dest_pdf)
            return
        except Exception:
            # Try LibreOffice if Word automation is unavailable or fails.
            pass

    if _libreoffice_available():
        try:
            _convert_docx_to_pdf_with_libreoffice(source, dest_pdf)
            return
        except Exception:
            # Keep previews available if LibreOffice cannot convert this file.
            pass

    _convert_docx_to_pdf_with_pymupdf(source, dest_pdf)


def get_page_size_pts(pdf_path: Path, page_index: int = 0) -> tuple[float, float]:
    """Return (width, height) of a PDF page in points."""
    geom = get_page_geom(pdf_path, page_index)
    return geom.width_pts, geom.height_pts


def get_page_geom(pdf_path: Path, page_index: int = 0) -> PageGeom:
    with pymupdf.open(pdf_path) as pdf:
        if page_index < 0 or page_index >= pdf.page_count:
            raise IndexError(f"Page {page_index + 1} is out of range.")
        rect = pdf[page_index].rect
        return PageGeom(float(rect.width), float(rect.height))


def clamp_zoom(zoom: float) -> float:
    return max(MIN_ZOOM, min(MAX_ZOOM, float(zoom)))


def fit_width_zoom(
    *,
    stage_width_px: float = STAGE_WIDTH_ESTIMATE_PX,
) -> float:
    """Expand page toward the stage width (may be >100% of reading width)."""
    if stage_width_px <= 0:
        return 1.0
    return clamp_zoom(stage_width_px / READING_WIDTH_PX)


def fit_page_zoom(
    page_width_pts: float,
    page_height_pts: float,
    *,
    stage_width_px: float = STAGE_WIDTH_ESTIMATE_PX,
    stage_height_px: float = STAGE_HEIGHT_PX,
) -> float:
    """Zoom so one full page fits inside the stage (width and height)."""
    if page_width_pts <= 0 or page_height_pts <= 0:
        return DEFAULT_ZOOM
    # At zoom=1.0, displayed width is READING_WIDTH_PX.
    height_at_100 = READING_WIDTH_PX * (page_height_pts / page_width_pts)
    zoom_h = stage_height_px / height_at_100 if height_at_100 > 0 else 1.0
    zoom_w = stage_width_px / READING_WIDTH_PX
    return clamp_zoom(min(zoom_h, zoom_w, 1.0))


def display_width_px(zoom: float) -> int:
    """On-screen page width in CSS pixels for the given zoom."""
    return max(160, int(round(READING_WIDTH_PX * clamp_zoom(zoom))))


def render_pdf_page_png(
    pdf_path: Path,
    page_index: int,
    *,
    target_width_px: int = RENDER_TARGET_WIDTH_PX,
) -> bytes:
    """Rasterize one PDF page to a sharp PNG for browser downscaling."""
    target_width_px = max(400, int(target_width_px))
    with pymupdf.open(pdf_path) as pdf:
        if page_index < 0 or page_index >= pdf.page_count:
            raise IndexError(f"Page {page_index + 1} is out of range.")
        page = pdf[page_index]
        width_pts = float(page.rect.width) or 1.0
        scale = target_width_px / width_pts
        pix = page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), alpha=False)
        return pix.tobytes("png")


def read_cached_pdf_bytes(pdf_path: Path) -> bytes:
    resolved = pdf_path.resolve()
    cache_root = PREVIEW_CACHE_DIR.resolve()
    resolved.relative_to(cache_root)
    return resolved.read_bytes()
