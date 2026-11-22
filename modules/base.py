"""Base types for interactive experiment modules."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ExperimentSpec:
    """Descriptor for a laboratory interactive experiment."""

    module_id: str
    title: str
    short_label: str
    description: str
    topic: str = ""
    status: str = "pending"
