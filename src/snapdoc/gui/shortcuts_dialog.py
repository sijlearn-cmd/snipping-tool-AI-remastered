"""Shortcuts dialog: change the capture keys, pick a preset, see clashes before saving (card 78).

One row per `hotkeys.ACTIONS` entry: a key box that records the next key press, and Reset. A warning
(a Windows or app meaning of the key) never blocks Save; two actions on one key do. Save hands the
keys to the capture and recorder flows; a key the system refuses keeps its old key and says so on
its row, and the dialog stays open. What the flows actually bound is what gets saved in QSettings.
"""

from __future__ import annotations

from PySide6.QtCore import QSettings, Signal
from PySide6.QtGui import QKeySequence
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QHBoxLayout,
    QKeySequenceEdit,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from snapdoc import hotkeys
from snapdoc.gui import theme
from snapdoc.gui.capture_flow import CaptureFlow
from snapdoc.gui.recorder_flow import RecorderFlow

PRESET_LABELS = {
    "fkeys": "F-keys (F8 to F11)",
    "printscreen": "Print Screen family",
    "ctrl_shift_digits": "Ctrl+Shift+digits",
}
HINT = "Press one key, with Ctrl, Alt or Shift if you like."


class _Row:
    """The widgets of one action."""

    def __init__(self, action: str):
        self.action = action
        self.label = QLabel(hotkeys.ACTIONS[action])
        self.edit = QKeySequenceEdit()
        self.edit.setMaximumSequenceLength(1)
        self.reset = QPushButton("Reset")
        self.note = QLabel()
        self.note.setWordWrap(True)
        self.refusal = ""  # the system's answer to the last Save, until the key is edited

    def text(self) -> str:
        return self.edit.keySequence().toString(QKeySequence.SequenceFormat.PortableText)

    def set_text(self, text: str) -> None:
        self.edit.blockSignals(True)
        self.edit.setKeySequence(QKeySequence(text))
        self.edit.blockSignals(False)


class ShortcutsDialog(QDialog):
    applied = Signal()  # after a Save: the keys in use may have changed

    def __init__(
        self,
        capture_flow: CaptureFlow,
        recorder_flow: RecorderFlow,
        qsettings: QSettings,
        parent: QWidget | None = None,
    ):
        super().__init__(parent)
        self.setWindowTitle("Shortcuts")
        self.capture_flow = capture_flow
        self.recorder_flow = recorder_flow
        self.qs = qsettings

        self.preset = QComboBox()
        self.preset.addItem("Custom", None)
        for key, label in PRESET_LABELS.items():
            self.preset.addItem(label, key)
        self.preset.activated.connect(self._on_preset)

        top = QHBoxLayout()
        top.addWidget(QLabel("Preset"))
        top.addWidget(self.preset, 1)
        layout = QVBoxLayout(self)
        layout.addLayout(top)

        self.rows: dict[str, _Row] = {}
        for action in hotkeys.ACTIONS:
            row = _Row(action)
            self.rows[action] = row
            line = QHBoxLayout()
            line.addWidget(row.label, 1)
            line.addWidget(row.edit, 2)
            line.addWidget(row.reset)
            layout.addLayout(line)
            layout.addWidget(row.note)
            row.set_text(self._current(action))
            row.edit.keySequenceChanged.connect(lambda _seq, r=row: self._on_edited(r))
            row.reset.clicked.connect(lambda _checked=False, r=row: self._reset(r))

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        self.save_btn = buttons.button(QDialogButtonBox.StandardButton.Save)
        self.cancel_btn = buttons.button(QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self._save)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        self._refresh()

    # ---------- reading the rows ----------
    def _current(self, action: str) -> str:
        if action == "record":
            return self.recorder_flow.key.text
        return self.capture_flow.keys[action].text

    def _parsed(self) -> dict[str, hotkeys.Hotkey | None]:
        return {a: hotkeys.parse(r.text()) for a, r in self.rows.items()}

    # ---------- edits ----------
    def _on_preset(self, index: int) -> None:
        keys = hotkeys.PRESETS.get(self.preset.itemData(index) or "")
        if keys is None:
            return
        for action, row in self.rows.items():
            row.refusal = ""
            row.set_text(keys[action])
        self._refresh()

    def _on_edited(self, row: _Row) -> None:
        row.refusal = ""
        self._refresh()

    def _reset(self, row: _Row) -> None:
        row.refusal = ""
        row.set_text(hotkeys.PRESETS[hotkeys.DEFAULT_PRESET][row.action])
        self._refresh()

    # ---------- warnings ----------
    def _refresh(self) -> None:
        parsed = self._parsed()
        valid = {a: k for a, k in parsed.items() if k is not None}
        shared: dict[str, list[str]] = {a: [] for a in self.rows}
        for a, b in hotkeys.duplicates(valid):
            shared[a].append(hotkeys.ACTIONS[b])
            shared[b].append(hotkeys.ACTIONS[a])
        tokens = theme.current_tokens()
        blocked = False
        for action, row in self.rows.items():
            key = parsed[action]
            colour = "warning"
            if row.refusal:
                note = row.refusal
            elif key is None:
                note, blocked = HINT, True
            elif shared[action]:
                note, blocked = "Also used by " + ", ".join(shared[action]), True
            else:
                note = hotkeys.windows_warning(key) or ""
            row.note.setText(note)
            row.note.setVisible(bool(note))
            row.note.setStyleSheet(f"color: {tokens['danger' if row.refusal else colour]};")
        self.save_btn.setEnabled(not blocked)
        self._sync_preset(parsed)

    def _sync_preset(self, parsed: dict[str, hotkeys.Hotkey | None]) -> None:
        texts = {a: k.text for a, k in parsed.items() if k is not None}
        chosen = next((name for name, keys in hotkeys.PRESETS.items() if keys == texts), None)
        self.preset.setCurrentIndex(max(self.preset.findData(chosen), 0))

    # ---------- save ----------
    def _save(self) -> None:
        bindings = {a: k for a, k in self._parsed().items() if k is not None}
        if len(bindings) != len(self.rows):
            return
        failed = dict(self.capture_flow.apply_hotkeys(bindings))
        failed.update(self.recorder_flow.apply_hotkeys(bindings))
        in_use = {**self.capture_flow.keys, "record": self.recorder_flow.key}
        for action in hotkeys.ACTIONS:
            self.qs.setValue(f"hotkeys/{action}", in_use[action].text)
        for action, row in self.rows.items():
            if action in failed:
                row.refusal = f"{failed[action]} — kept {in_use[action].text}"
                row.set_text(in_use[action].text)
        self.applied.emit()
        if failed:
            self._refresh()
        else:
            self.accept()
