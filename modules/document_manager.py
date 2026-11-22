"""Dynamic laboratory document storage, discovery, and upload helpers."""

from __future__ import annotations

import re
import zipfile
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import BinaryIO
from xml.etree import ElementTree as ET

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DOCUMENTS_DIR = PROJECT_ROOT / "documents"
DOCUMENTS_DIR = DEFAULT_DOCUMENTS_DIR
ALLOWED_DOCUMENT_EXTENSIONS: frozenset[str] = frozenset({".docx"})
DOCX_MIME = (
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
)


@dataclass(frozen=True)
class DocumentInfo:
    """Metadata for a document that exists on disk."""

    filename: str
    path: Path
    size_bytes: int
    modified_at: datetime

    @property
    def extension(self) -> str:
        return self.path.suffix.lstrip(".").upper() or "FILE"

    @property
    def file_type(self) -> str:
        if self.path.suffix.lower() == ".docx":
            return "Word document"
        return "Document"

    @property
    def size_label(self) -> str:
        return format_file_size(self.size_bytes)

    @property
    def modified_label(self) -> str:
        return self.modified_at.strftime("%Y-%m-%d %H:%M")

    @property
    def mime_type(self) -> str:
        if self.path.suffix.lower() == ".docx":
            return DOCX_MIME
        return "application/octet-stream"


@dataclass(frozen=True)
class UploadResult:
    """Outcome of a single upload attempt."""

    success: bool
    original_name: str
    saved_name: str | None = None
    message: str = ""


def get_documents_dir(documents_dir: Path | None = None) -> Path:
    """Return the configured documents directory, creating it if needed."""
    path = Path(documents_dir) if documents_dir is not None else DEFAULT_DOCUMENTS_DIR
    path.mkdir(parents=True, exist_ok=True)
    return path


def format_file_size(num_bytes: int) -> str:
    size = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            if unit == "B":
                return f"{int(size)} {unit}"
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{num_bytes} B"


def sanitize_filename(filename: str) -> str:
    """Return a safe basename with invalid characters removed."""
    name = Path(filename).name.strip()
    name = name.replace("\x00", "")
    name = re.sub(r'[<>:"/\\|?*]', "_", name)
    name = re.sub(r"\s+", " ", name).strip(" .")
    return name


def is_allowed_document(filename: str) -> bool:
    return Path(filename).suffix.lower() in ALLOWED_DOCUMENT_EXTENSIONS


def unique_destination(directory: Path, filename: str) -> Path:
    """Choose a non-colliding path; never overwrite an existing file."""
    candidate = directory / filename
    if not candidate.exists():
        return candidate

    stem = candidate.stem
    suffix = candidate.suffix
    index = 1
    while True:
        alternate = directory / f"{stem}_{index}{suffix}"
        if not alternate.exists():
            return alternate
        index += 1


def list_documents(
    *,
    search_query: str | None = None,
    sort_by: str = "modified_desc",
    documents_dir: Path | None = None,
) -> list[DocumentInfo]:
    """Discover uploaded documents from storage. No hardcoded filenames."""
    directory = get_documents_dir(documents_dir)
    query = (search_query or "").strip().lower()
    documents: list[DocumentInfo] = []

    for path in directory.iterdir():
        if not path.is_file():
            continue
        if path.name.startswith("."):
            continue
        # Skip Word/Office lock / temp files (e.g. ~$Document.docx).
        if path.name.startswith("~$"):
            continue
        if path.suffix.lower() not in ALLOWED_DOCUMENT_EXTENSIONS:
            continue

        if query and query not in path.name.lower():
            continue

        try:
            stat = path.stat()
        except OSError:
            continue

        documents.append(
            DocumentInfo(
                filename=path.name,
                path=path,
                size_bytes=stat.st_size,
                modified_at=datetime.fromtimestamp(stat.st_mtime),
            )
        )

    return _sort_documents(documents, sort_by)


def document_count(documents_dir: Path | None = None) -> int:
    return len(list_documents(documents_dir=documents_dir))


def read_document_bytes(document: DocumentInfo) -> bytes:
    return document.path.read_bytes()


def get_document_by_name(
    filename: str,
    documents_dir: Path | None = None,
) -> DocumentInfo | None:
    safe_name = sanitize_filename(filename)
    for document in list_documents(documents_dir=documents_dir):
        if document.filename == safe_name:
            return document
    return None


def save_uploaded_document(
    uploaded_file: BinaryIO,
    original_name: str,
    *,
    documents_dir: Path | None = None,
) -> UploadResult:
    """Validate and persist an uploaded document without overwriting."""
    directory = get_documents_dir(documents_dir)
    safe_name = sanitize_filename(original_name)

    if not safe_name:
        return UploadResult(
            success=False,
            original_name=original_name,
            message="Invalid filename.",
        )

    if not is_allowed_document(safe_name):
        return UploadResult(
            success=False,
            original_name=original_name,
            message="Only .docx files are supported.",
        )

    destination = unique_destination(directory, safe_name)
    try:
        data = uploaded_file.read()
        if not data:
            return UploadResult(
                success=False,
                original_name=original_name,
                message="Uploaded file is empty.",
            )
        destination.write_bytes(data)
    except OSError as exc:
        return UploadResult(
            success=False,
            original_name=original_name,
            message=f"Could not save file: {exc}",
        )

    renamed = destination.name != safe_name
    message = (
        f"Saved as `{destination.name}` to avoid overwriting an existing file."
        if renamed
        else f"Uploaded `{destination.name}` successfully."
    )
    return UploadResult(
        success=True,
        original_name=original_name,
        saved_name=destination.name,
        message=message,
    )


def _sort_documents(documents: list[DocumentInfo], sort_by: str) -> list[DocumentInfo]:
    if sort_by == "name_asc":
        return sorted(documents, key=lambda d: d.filename.lower())
    if sort_by == "name_desc":
        return sorted(documents, key=lambda d: d.filename.lower(), reverse=True)
    if sort_by == "modified_asc":
        return sorted(documents, key=lambda d: d.modified_at)
    # Default: newest first
    return sorted(documents, key=lambda d: d.modified_at, reverse=True)


_W_NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}


def extract_docx_text(path: Path, *, max_paragraphs: int = 80) -> list[str]:
    """Extract plain paragraph text from a .docx file (no extra dependencies)."""
    paragraphs: list[str] = []
    try:
        with zipfile.ZipFile(path) as archive:
            xml_bytes = archive.read("word/document.xml")
    except (OSError, KeyError, zipfile.BadZipFile):
        return []

    try:
        root = ET.fromstring(xml_bytes)
    except ET.ParseError:
        return []

    for paragraph in root.iter(f"{{{_W_NS['w']}}}p"):
        texts = [
            (node.text or "")
            for node in paragraph.iter(f"{{{_W_NS['w']}}}t")
        ]
        line = "".join(texts).strip()
        if line:
            paragraphs.append(line)
        if len(paragraphs) >= max_paragraphs:
            break
    return paragraphs


def resolve_experiment_module_id(filename: str) -> str | None:
    """Map a laboratory document filename to an experiment module when possible."""
    name = filename.lower()
    if "experiment_01" in name or ("images" in name and "experiment" in name):
        return "image_processing"
    if "experiment_02" in name or "edge" in name:
        return "edge_detection"
    if "experiment_03" in name or "histogram" in name:
        return "histogram"
    if "experiment_04" in name or "surf" in name:
        return "surf"
    if "experiment_05" in name or "pca" in name:
        return "pca"
    if "experiment_06" in name or "yolo" in name:
        return "yolov8"
    if "experiment_07" in name or "segmentation" in name or "segmetation" in name:
        return "segmentation"
    return None
