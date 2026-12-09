"""Connect the editor's all-steps sensitive-data search to the document and the step list (card 73)."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from snapdoc.gui.main_window import MainWindow


def connect(window: MainWindow) -> None:
    """Give the editor's RedactionFlow the steps, a way to select one, and a listener for its result."""
    flow = window.editor.redaction_flow
    flow.steps_provider = lambda: list(window.doc.steps)
    flow.goto_step = lambda step_id: window.step_flow.refresh(step_id)
    flow.allRedactionsAccepted.connect(lambda batch: on_all_redactions(window, batch))


def on_all_redactions(window: MainWindow, batch: list) -> None:
    """Add each step's marks as one undo step, then redraw and save once."""
    known = {s.id for s in window.doc.steps}
    added = False
    for step_id, marks in batch:
        if step_id in known and marks:
            window.doc.add_annotations(step_id, marks)
            added = True
    if not added:
        return
    window.editor.refresh()
    window.steps_panel.refresh_labels(window.doc.steps)
    window.save_session()
