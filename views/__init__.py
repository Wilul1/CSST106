"""Top-level VisionLab views."""

from views.dashboard import render_dashboard
from views.laboratory_activities import render_laboratory_activities
from views.interactive_experiments import render_interactive_experiments
from views.input_sandbox import render_input_sandbox
from views.about import render_about

__all__ = [
    "render_dashboard",
    "render_laboratory_activities",
    "render_interactive_experiments",
    "render_input_sandbox",
    "render_about",
]
