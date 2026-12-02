"""Undo / redo for the marks on each step. No Qt, in memory only (never saved).

For every step we keep two stacks of snapshots (copies of its annotation list):
"undo" holds earlier states, "redo" holds states we stepped back from.
A new edit clears "redo", like in any editor.
"""

from __future__ import annotations

import copy
from collections import defaultdict
from typing import Any


class History:
    def __init__(self, max: int = 100):  # noqa: A002 - the card names this argument "max"
        self.max = max
        self._undo: defaultdict[str, list[list[Any]]] = defaultdict(list)
        self._redo: defaultdict[str, list[list[Any]]] = defaultdict(list)

    def push(self, step_id: str, annotations: list[Any]) -> None:
        """Remember the marks as they are *before* an edit. Clears this step's redo list."""
        stack = self._undo[step_id]
        stack.append(copy.deepcopy(annotations))
        del stack[: -self.max]  # keep only the newest `max` snapshots
        self._redo[step_id].clear()

    def undo(self, step_id: str, current: list[Any]) -> list[Any] | None:
        """The marks to restore, or None if there is nothing to undo. `current` becomes redo-able."""
        if not self._undo[step_id]:
            return None
        self._redo[step_id].append(copy.deepcopy(current))
        return self._undo[step_id].pop()

    def redo(self, step_id: str, current: list[Any]) -> list[Any] | None:
        """The marks to restore, or None if there is nothing to redo. `current` becomes undo-able."""
        if not self._redo[step_id]:
            return None
        self._undo[step_id].append(copy.deepcopy(current))
        return self._redo[step_id].pop()

    def can_undo(self, step_id: str) -> bool:
        return bool(self._undo[step_id])

    def can_redo(self, step_id: str) -> bool:
        return bool(self._redo[step_id])

    def forget(self, step_id: str) -> None:
        """Drop one step's history (e.g. when the step is removed)."""
        self._undo.pop(step_id, None)
        self._redo.pop(step_id, None)
