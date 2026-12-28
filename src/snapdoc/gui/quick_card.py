"""Quick card: a small always-on-top card in the screen corner after each capture.

The tester types a caption and clicks Pass or Fail without going back to SnapDoc. One job only:
turn the card's buttons into `Document` edits (through `MainWindow`), then autosave.
A caption typed on the card is saved however the card closes (except Undo capture); an untouched
card never writes its caption, so it can't overwrite one typed in the main window.
`connect(window)` wires it to `CaptureFlow.captured`; `main_window.py` calls it once.
The card is closed before anything grabs the screen, so it never ends up in a screenshot.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from PySide6.QtCore import QEvent, QObject, QSettings, Qt, QTimer
from PySide6.QtGui import QCloseEvent, QCursor, QEnterEvent, QGuiApplication, QPixmap
from PySide6.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QPushButton, QVBoxLayout, QWidget

from snapdoc import window_info
from snapdoc.gui import theme
from snapdoc.gui.qt_utils import pil_to_pixmap

if TYPE_CHECKING:
    from snapdoc.gui.main_window import MainWindow

SETTING_KEY = "capture/quick_card"  # QSettings, default on
FADE_MS = 6000
MARGIN = 16
THUMB_SIZE = (200, 120)


def enabled(qs: QSettings) -> bool:
    return qs.value(SETTING_KEY, True, type=bool)


class QuickCard(QWidget):
    """A frameless tool window that never takes focus; it closes itself after FADE_MS.

    After Pass / Fail / Enter / Undo it gives focus back to the app the tester was in.
    """

    focus_kwargs: dict[str, Any] = {}  # tests inject a fake user32 / platform here

    def __init__(self, window: MainWindow, step_id: str):
        super().__init__(
            None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.WindowDoesNotAcceptFocus
        )
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.w = window
        self.step_id = step_id
        self.hovered = False
        self.edited = False  # the tester changed the card's caption and it isn't saved yet
        self.typed_over = ""  # the step's caption when the tester last typed on the card
        self.previous_window: int | None = None
        step = window.doc.get(step_id)

        self.thumb = QLabel()
        self.thumb.setAlignment(Qt.AlignCenter)
        self.thumb.setPixmap(self._thumbnail(step.image_path))
        self.caption = QLineEdit(step.caption)
        self.caption.setPlaceholderText("Caption")
        self.caption.setFocusPolicy(Qt.ClickFocus)
        self.caption.textEdited.connect(self._on_text_edited)  # not emitted by program changes
        self.pass_btn = QPushButton("✓ Pass")
        self.fail_btn = QPushButton("✕ Fail")
        self.markup_btn = QPushButton("Mark up")
        self.undo_btn = QPushButton("Undo capture")
        for b in (self.pass_btn, self.fail_btn, self.markup_btn, self.undo_btn):
            b.setFocusPolicy(Qt.NoFocus)
        self.pass_btn.clicked.connect(lambda: self._finish("pass"))
        self.fail_btn.clicked.connect(lambda: self._finish("fail"))
        self.markup_btn.clicked.connect(self._mark_up)
        self.undo_btn.clicked.connect(self._undo)
        self.caption.returnPressed.connect(lambda: self._finish(None))

        verdicts = QHBoxLayout()
        verdicts.addWidget(self.pass_btn)
        verdicts.addWidget(self.fail_btn)
        extras = QHBoxLayout()
        extras.addWidget(self.markup_btn)
        extras.addWidget(self.undo_btn)
        layout = QVBoxLayout(self)
        for part in (self.thumb, self.caption):
            layout.addWidget(part)
        layout.addLayout(verdicts)
        layout.addLayout(extras)

        t = theme.current_tokens()
        if t:
            self.setStyleSheet(
                f"QuickCard {{ background: {t['panel']}; border: 1px solid {t['border_strong']};"
                f" border-radius: {theme.RADIUS['overlay']}px; }} QLabel {{ color: {t['text']}; }}"
            )

        self.fade_timer = QTimer(self)
        self.fade_timer.setSingleShot(True)
        self.fade_timer.setInterval(FADE_MS)
        self.fade_timer.timeout.connect(self._on_fade)
        window.installEventFilter(self)  # a Tool window is not closed when the app quits

    @staticmethod
    def _thumbnail(path: str) -> QPixmap:
        from PIL import Image

        with Image.open(path) as im:
            small = im.convert("RGB")
            small.thumbnail(THUMB_SIZE)
        return pil_to_pixmap(small)

    # ---------- placement and timing ----------
    def popup(self) -> None:
        """Show in the bottom-right of the screen the cursor is on, without taking focus."""
        screen = QGuiApplication.screenAt(QCursor.pos()) or QGuiApplication.primaryScreen()
        self.adjustSize()
        self.previous_window = window_info.foreground_handle(**self.focus_kwargs)
        area = screen.availableGeometry()
        self.move(area.right() - self.width() - MARGIN, area.bottom() - self.height() - MARGIN)
        self.show()
        self.fade_timer.start()

    def has_caption_focus(self) -> bool:
        return self.caption.hasFocus()

    def _on_fade(self) -> None:
        if self.hovered or self.has_caption_focus():
            self.fade_timer.start()  # check again later
        else:
            self.close()

    def enterEvent(self, e: QEnterEvent) -> None:
        self.hovered = True
        self.fade_timer.stop()
        super().enterEvent(e)

    def leaveEvent(self, e: QEvent) -> None:
        self.hovered = False
        self.fade_timer.start()
        super().leaveEvent(e)

    def eventFilter(self, obj: QObject, e: QEvent) -> bool:
        if obj is self.w and e.type() == QEvent.Close:
            self.close()
        return False

    def closeEvent(self, e: QCloseEvent) -> None:
        """Timeout, new capture, recording or quit: keep what was typed."""
        if self._save_caption():
            self.w.step_flow.refresh()
            self.w.save_session()
        super().closeEvent(e)

    # ---------- actions (all edits go through Document) ----------
    def _has_step(self) -> bool:
        return any(s.id == self.step_id for s in self.w.doc.steps)

    def _restore_focus(self) -> None:
        """Give focus back to the app under test (never raises; does nothing if unknown)."""
        if self.previous_window is not None:
            window_info.activate(self.previous_window, **self.focus_kwargs)

    def _on_text_edited(self, _text: str) -> None:
        self.edited = True
        if self._has_step():
            self.typed_over = self.w.doc.get(self.step_id).caption

    def _save_caption(self) -> bool:
        """The one place the card writes its caption. True if it did."""
        if not self.edited or not self._has_step():
            return False
        self.edited = False
        if self.w.doc.get(self.step_id).caption != self.typed_over:
            return False  # retyped in the main window since; the later text wins
        self.w.doc.set_caption(self.step_id, self.caption.text())
        return True

    def _finish(self, status: str | None) -> None:
        if self._has_step():
            self._save_caption()
            if status:
                self.w.doc.set_status(self.step_id, status)
            self.w.step_flow.refresh()
            self.w.save_session()
        self.close()
        self._restore_focus()

    def _undo(self) -> None:
        self.edited = False  # the step goes away; save nothing
        if self._has_step():
            self.w.step_flow.delete_steps([self.step_id])
        self.close()
        self._restore_focus()

    def _mark_up(self) -> None:
        if self._has_step():
            self._save_caption()
            self.w.step_flow.refresh(self.step_id)
            self.w.schedule_save()
            self.w.showNormal() if self.w.isMinimized() else None
            self.w.raise_()
            self.w.activateWindow()
        self.close()


def connect(window: MainWindow) -> None:
    """Show a card for every step added by a capture (not imports or the recorder)."""
    window.quick_card = None
    window.capture_flow.starting.connect(lambda: close_open(window))
    window.capture_flow.captured.connect(lambda *_: _on_captured(window))


def close_open(window: MainWindow) -> None:
    """Close the open card, if any (`close()` hides it at once; deletion happens later)."""
    if window.quick_card is not None:
        window.quick_card.close()


def _on_captured(window: MainWindow) -> None:
    if not enabled(window.qs):
        return
    steps = window.doc.steps
    # step_flow.on_captured ran first; skip if it failed to add a step
    if not steps or steps[-1].id == getattr(window, "_quick_card_last", None):
        return
    window._quick_card_last = steps[-1].id
    close_open(window)
    card = QuickCard(window, steps[-1].id)
    window.quick_card = card
    card.destroyed.connect(
        lambda *_: setattr(window, "quick_card", None) if window.quick_card is card else None
    )
    card.popup()
