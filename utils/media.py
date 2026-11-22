"""Upload validation and media helpers for the Input Sandbox."""

from __future__ import annotations

from pathlib import Path

ALLOWED_IMAGE_TYPES: frozenset[str] = frozenset({"jpg", "jpeg", "png", "bmp"})
ALLOWED_VIDEO_TYPES: frozenset[str] = frozenset({"mp4", "avi", "mov"})
ALLOWED_UPLOAD_TYPES: frozenset[str] = ALLOWED_IMAGE_TYPES | ALLOWED_VIDEO_TYPES

IMAGE_MIME_HINTS: dict[str, str] = {
    "jpg": "image/jpeg",
    "jpeg": "image/jpeg",
    "png": "image/png",
    "bmp": "image/bmp",
}

VIDEO_MIME_HINTS: dict[str, str] = {
    "mp4": "video/mp4",
    "avi": "video/x-msvideo",
    "mov": "video/quicktime",
}


def extension_of(filename: str) -> str:
    """Return a normalized file extension without the leading dot."""
    return Path(filename).suffix.lower().lstrip(".")


def is_allowed_upload(filename: str) -> bool:
    """Validate whether a filename uses an accepted sandbox extension."""
    return extension_of(filename) in ALLOWED_UPLOAD_TYPES


def is_image(filename: str) -> bool:
    return extension_of(filename) in ALLOWED_IMAGE_TYPES


def is_video(filename: str) -> bool:
    return extension_of(filename) in ALLOWED_VIDEO_TYPES


def accept_type_list() -> list[str]:
    """Streamlit uploader type list."""
    return sorted(ALLOWED_UPLOAD_TYPES)
