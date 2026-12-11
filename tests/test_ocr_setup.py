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


def _engine_loads(monkeypatch, error: Exception | None = None):
    """Make the dialog's start-up check of the engine pass, or fail with `error`."""

    def fake_recognize(img, models=None):
        if error is not None:
            raise error
        return []

    monkeypatch.setattr(ocr, "recognize", fake_recognize)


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
    _engine_loads(monkeypatch)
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


def _broken_engine() -> ocr.OcrUnavailable:
    err = ocr.OcrUnavailable("Text recognition is not available.")
    err.__cause__ = OSError("DLL load failed: onnxruntime.dll")
    return err


def test_progress_shows_mb(qtbot, monkeypatch, missing):
    dialog = ocr_setup.OcrSetupDialog(None)
    qtbot.addWidget(dialog)
    dialog._on_progress(34_000_000, 95_000_000)
    assert "34 of 95 MB" in dialog.status.text()
    dialog._on_progress(95_000_000, 95_000_000)
    assert dialog.status.text() == "Unpacking…"


def test_success_says_ready(qtbot, monkeypatch, missing):
    monkeypatch.setattr(ocr_models, "download", lambda progress=None, opener=None: None)
    _engine_loads(monkeypatch)
    dialog = ocr_setup.OcrSetupDialog(None)
    qtbot.addWidget(dialog)
    dialog.download_btn.click()
    qtbot.waitUntil(lambda: dialog.finished_download, timeout=5000)
    assert dialog.succeeded
    assert "ready" in dialog.text.text() and "Looking for sensitive data now" in dialog.text.text()
    assert dialog.result() != QDialog.DialogCode.Accepted  # waits for OK (or 1.5 s)
    dialog.ok_btn.click()
    assert dialog.result() == QDialog.DialogCode.Accepted


def test_downloaded_but_engine_fails_shows_reason(qtbot, monkeypatch, missing, tmp_path):
    monkeypatch.setenv("SNAPDOC_OCR_DIR", str(tmp_path / "ocr"))
    monkeypatch.setattr(ocr_models, "download", lambda progress=None, opener=None: None)
    _engine_loads(monkeypatch, _broken_engine())
    opened = []
    monkeypatch.setattr(ocr_setup.QDesktopServices, "openUrl", lambda url: opened.append(url) or True)
    dialog = ocr_setup.OcrSetupDialog(None)
    qtbot.addWidget(dialog)
    dialog.download_btn.click()
    qtbot.waitUntil(lambda: dialog.finished_download, timeout=5000)
    assert not dialog.succeeded
    assert "DLL load failed" in dialog.text.text() and str(tmp_path / "ocr") in dialog.text.text()
    assert not dialog.download_btn.isVisibleTo(dialog) and not dialog.download_btn.isEnabled()
    assert dialog.folder_btn.isVisibleTo(dialog)
    dialog.folder_btn.click()
    assert len(opened) == 1 and opened[0].toLocalFile() == str(tmp_path / "ocr")


def test_installed_but_broken_no_download_offer(qtbot, monkeypatch, missing, tmp_path):
    monkeypatch.setenv("SNAPDOC_OCR_DIR", str(tmp_path / "ocr"))
    monkeypatch.setattr(ocr_models, "is_installed", lambda: True)
    _engine_loads(monkeypatch, _broken_engine())
    seen: list[ocr_setup.OcrSetupDialog] = []
    monkeypatch.setattr(ocr_setup.OcrSetupDialog, "exec", lambda self: seen.append(self) or 0)
    assert ocr_setup.ensure_ocr(None) is False
    dialog = seen[0]
    qtbot.addWidget(dialog)
    assert "installed but could not start" in dialog.text.text()
    assert "DLL load failed" in dialog.text.text()
    assert not dialog.download_btn.isVisibleTo(dialog)
    assert dialog.folder_btn.isVisibleTo(dialog)


def test_offline_message(qtbot, monkeypatch, missing, tmp_path):
    monkeypatch.setenv("SNAPDOC_OCR_DIR", str(tmp_path / "ocr"))

    def offline(progress=None, opener=None):
        raise ocr_models.ModelDownloadError(
            f"Could not be reached at files.pythonhosted.org. Copy the files into this folder: {ocr_models.model_dir()}"
        )

    monkeypatch.setattr(ocr_models, "download", offline)
    dialog = ocr_setup.OcrSetupDialog(None)
    qtbot.addWidget(dialog)
    dialog.download_btn.click()
    qtbot.waitUntil(lambda: dialog.finished_download, timeout=5000)
    assert "files.pythonhosted.org" in dialog.text.text() and str(tmp_path / "ocr") in dialog.text.text()
    assert dialog.cancel_btn.text() == "Close" and dialog.cancel_btn.isEnabled()
    assert not dialog.succeeded
