"""Suggested redactions, held in memory only, until the tester accepts them (no Qt).

A `Review` wraps the `Finding`s the sensitive-data finder returned for one step. The found text
stays here and is never saved: only the accepted rectangles become ordinary black Redact marks
(black keeps no original pixels, unlike pixelate or blur).
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

from snapdoc.imaging.annotations import Redact
from snapdoc.sensitive import Finding


@dataclass
class Proposal:
    finding: Finding
    accepted: bool = True


class Review:
    def __init__(self, step_id: str, findings: list[Finding]) -> None:
        self.step_id = step_id
        self.proposals = [Proposal(f) for f in findings]

    def toggle(self, i: int) -> None:
        self.proposals[i].accepted = not self.proposals[i].accepted

    def accept_all(self) -> None:
        for p in self.proposals:
            p.accepted = True

    def reject_all(self) -> None:
        for p in self.proposals:
            p.accepted = False

    def hit(self, x: float, y: float) -> int | None:
        """Index of the proposal under an image point; the last one drawn (topmost) wins."""
        for i in range(len(self.proposals) - 1, -1, -1):
            f = self.proposals[i].finding
            if f.x <= x < f.x + f.w and f.y <= y < f.y + f.h:
                return i
        return None

    def counts(self) -> tuple[int, int]:
        """(accepted, total)."""
        return sum(p.accepted for p in self.proposals), len(self.proposals)

    def to_marks(self, pad: int = 2) -> list[Redact]:
        """Black Redact marks for the accepted proposals, `pad` px bigger per side, never below 0."""
        marks = []
        for p in self.proposals:
            if not p.accepted:
                continue
            f = p.finding
            x, y = max(0, f.x - pad), max(0, f.y - pad)
            marks.append(Redact(x, y, f.x + f.w + pad - x, f.y + f.h + pad - y, "black"))
        return marks


def summary(reviews: Iterable[Review]) -> tuple[int, int, int]:
    """(findings, steps with findings, selected) over the reviews of several steps."""
    found = steps = selected = 0
    for r in reviews:
        accepted, total = r.counts()
        found += total
        selected += accepted
        steps += 1 if total else 0
    return found, steps, selected
