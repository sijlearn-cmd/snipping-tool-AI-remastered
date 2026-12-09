"""Offer the text-recognition download (card 69). The dialog's exec is patched: a modal box hangs the run."""

from __future__ import annotations

import pytest
from PIL import Image
from PySide6.QtWidgets import QDialog

from snapdoc import ocr, ocr_models
from snapdoc.document import Document
from snapdoc.gui import ocr_setup, redaction_flow
from snapdoc.gui.step_editor import StepEditor


@pytest.fixture
def missing(monkeypatch):
    monkeypatch.setattr(ocr, "available", lambda models=None: False)


def _run_with(qtbot, monkeypatch, click: bool):
    seen: list[ocr_setup.OcrSetupDialog] = []

    def fake_exec(self):
        seen.append(self)
        if click:
            self.download_btn.click()
            qtbot.waitUntil(lambda: self.finished_download, timeout=5000)
        else:
            self.cancel_btn.click()
        return self.result()

    monkeypatch.setattr(ocr_setup.OcrSetupDialog, "exec", fake_exec)
    return seen


def test_available_returns_true(monkeypatch):
    monkeypatch.setattr(ocr, "available", lambda models=None: True)

    def boom(self):
        raise AssertionError("no dialog expected")

    monkeypatch.setattr(ocr_setup.OcrSetupDialog, "exec", boom)
    assert ocr_setup.ensure_ocr(None) is True


def test_cancel_returns_false(qtbot, monkeypatch, missing):
    called = []
    monkeypatch.setattr(ocr_models, "download", lambda *a, **k: called.append(1))
    seen = _run_with(qtbot, monkeypatch, click=False)
    assert ocr_setup.ensure_ocr(None) is False
    assert called == []
    text = seen[0].text.text()
    assert f"{ocr_setup.size_mb()} MB" in text and ocr_setup.source_hosts() in text
    assert "never leave this PC" in text
    assert seen[0].result() == QDialog.DialogCode.Rejected


def test_download_success(qtbot, monkeypatch, missing):
    def fake_download(progress=None, opener=None):
        progress(50, 100)
        progress(100, 100)

    monkeypatch.setattr(ocr_models, "download", fake_download)
    seen = _run_with(qtbot, monkeypatch, click=True)
    assert ocr_setup.ensure_ocr(None) is True
    assert seen[0].bar.value() == 100


def test_download_failure_message(qtbot, monkeypatch, missing, tmp_path):
    monkeypatch.setenv("SNAPDOC_OCR_DIR", str(tmp_path / "ocr"))
    message = f"Could not be reached. Copy the files into this folder: {ocr_models.model_dir()}"

    def fail(progress=None, opener=None):
        raise ocr_models.ModelDownloadError(message)

    monkeypatch.setattr(ocr_models, "download", fail)
    seen = _run_with(qtbot, monkeypatch, click=True)
    assert ocr_setup.ensure_ocr(None) is False
    assert seen[0].text.text() == message
    assert str(tmp_path / "ocr") in seen[0].text.text()


def test_find_sensitive_calls_ensure_ocr(qtbot, tmp_path, monkeypatch, missing):
    doc = Document(tmp_path)
    step = doc.add_image(Image.new("RGB", (200, 100), "white"), "s")
    ed = StepEditor()
    qtbot.addWidget(ed)
    ed.set_step(step)
    calls = []
    monkeypatch.setattr(redaction_flow, "ensure_ocr", lambda parent: calls.append(parent) or False)
    ed.redaction_flow.find()
    assert calls == [ed]
    assert ed.redaction_flow.last_message == redaction_flow.UNAVAILABLE
    assert ed.redaction_flow.review is None
