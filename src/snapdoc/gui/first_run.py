"""A thin strip of three tips shown until the tester clicks "Got it" (card 90)."""

from __future__ import annotations

from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QWidget

from snapdoc import APP_NAME, hotkeys
from snapdoc.gui.theme import SPACING, set_role

DONE_KEY = "ui/first_run_done"


class FirstRunTips(QFrame):
    """Capture, caption, export: one line each. Hidden for good once dismissed."""

    def __init__(self, qs: QSettings | None = None, parent: QWidget | None = None):
        super().__init__(parent)
        self.qs = qs or QSettings(APP_NAME, APP_NAME)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(SPACING["s"], SPACING["xs"], SPACING["s"], SPACING["xs"])
        lay.setSpacing(SPACING["xl"])  # 24 px between tips
        region = hotkeys.load({"region": str(self.qs.value("hotkeys/region", ""))})["region"].text
        texts = (
            f"1 Capture: press {region} and drag over the area.",
            "2 Caption: type what happened and mark the result.",
            "3 Export: click Export for a Word or PDF report.",
        )
        self.tip_labels = [QLabel(t) for t in texts]
        for label in self.tip_labels:
            set_role(label, "caption")
            label.setWordWrap(True)  # a long tip wraps instead of being cut off
            lay.addWidget(label)  # no stretch: each tip is as wide as its text
        lay.addStretch(1)  # keeps "Got it" on the right
        self.got_it = QPushButton("Got it")
        self.got_it.clicked.connect(self.dismiss)
        lay.addWidget(self.got_it)
        self.setVisible(not self._done())

    def _done(self) -> bool:
        return str(self.qs.value(DONE_KEY, "false")).lower() in ("true", "1")

    def dismiss(self) -> None:
        self.qs.setValue(DONE_KEY, True)
        self.qs.sync()
        self.hide()
