"""Non-destructive image editing: annotations and operations stored as data, drawn at export.

No Qt here, so it is fully unit-tested and reused by every export format.
"""

from snapdoc.imaging.annotations import ANNOTATIONS, Annotation, Box, Highlight
from snapdoc.imaging.operations import OPERATIONS, Operation, Resize
from snapdoc.imaging.render import has_edits, render_step, rendered_path

__all__ = [
    "ANNOTATIONS",
    "Annotation",
    "Box",
    "Highlight",
    "OPERATIONS",
    "Operation",
    "Resize",
    "has_edits",
    "render_step",
    "rendered_path",
]
