"""Compatibility exports for laboratory document helpers."""

from modules.document_manager import (
    ALLOWED_DOCUMENT_EXTENSIONS,
    DEFAULT_DOCUMENTS_DIR,
    DOCX_MIME,
    DocumentInfo,
    UploadResult,
    document_count,
    get_document_by_name,
    get_documents_dir,
    list_documents,
    read_document_bytes,
    save_uploaded_document,
)

# Public alias used by UI and docs.
DOCUMENTS_DIR = DEFAULT_DOCUMENTS_DIR

__all__ = [
    "ALLOWED_DOCUMENT_EXTENSIONS",
    "DEFAULT_DOCUMENTS_DIR",
    "DOCUMENTS_DIR",
    "DOCX_MIME",
    "DocumentInfo",
    "UploadResult",
    "document_count",
    "get_document_by_name",
    "get_documents_dir",
    "list_documents",
    "read_document_bytes",
    "save_uploaded_document",
]
