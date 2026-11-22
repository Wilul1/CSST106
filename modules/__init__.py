"""Interactive experiment module registry."""

from __future__ import annotations

from modules.base import ExperimentSpec
from modules import (
    edge_detection,
    histogram,
    image_processing,
    pca,
    segmentation,
    surf,
    yolov8,
)

EXPERIMENT_MODULES: tuple[ExperimentSpec, ...] = (
    image_processing.SPEC,
    edge_detection.SPEC,
    histogram.SPEC,
    surf.SPEC,
    pca.SPEC,
    yolov8.SPEC,
    segmentation.SPEC,
)


def get_experiment(module_id: str) -> ExperimentSpec | None:
    """Look up an experiment specification by module id."""
    for spec in EXPERIMENT_MODULES:
        if spec.module_id == module_id:
            return spec
    return None


def list_experiments() -> tuple[ExperimentSpec, ...]:
    return EXPERIMENT_MODULES
