"""Non-destructive image editing: annotations and operations stored as data, drawn at export.

No Qt here, so it is fully unit-tested and reused by every export format.
"""

from snapdoc.imaging.annotations import ANNOTATIONS, Annotation, Arrow, Box, Ellipse, Highlight, Line
from snapdoc.imaging.operations import OPERATIONS, Crop, Operation, Resize
from snapdoc.imaging.render import has_edits, render_step, rendered_path

__all__ = [
    "ANNOTATIONS",
    "Annotation",
    "Arrow",
    "Box",
    "Ellipse",
    "Highlight",
    "Line",
    "OPERATIONS",
    "Operation",
    "Crop",
    "Resize",
    "has_edits",
    "render_step",
    "rendered_path",
]
