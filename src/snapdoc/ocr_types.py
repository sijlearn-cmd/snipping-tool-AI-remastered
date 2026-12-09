"""Plain data for recognised text (no Qt, no OCR engine)."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TextBox:
    """A piece of text found in a screenshot and where it sits, in image pixels."""

    text: str
    x: int
    y: int
    w: int
    h: int
    confidence: float = 1.0

    def sub_box(self, start: int, end: int) -> tuple[int, int, int, int]:
        """Rectangle `(x, y, w, h)` of `text[start:end]`.

        Each character gets an equal share of the width. The rectangle is widened by one
        character each side (recognised boxes are rarely exact) and clamped to this box.
        """
        if not self.text:
            return (self.x, self.y, self.w, self.h)
        char_w = self.w / len(self.text)
        left = max(self.x, round(self.x + (start - 1) * char_w))
        right = min(self.x + self.w, round(self.x + (end + 1) * char_w))
        return (left, self.y, max(0, right - left), self.h)
