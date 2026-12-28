"""Session storage: save, load, backups and damaged files."""

import json
import os
from pathlib import Path

import pytest
from PIL import Image, ImageChops
from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QWidget

from snapdoc import session
from snapdoc.document import Document
from snapdoc.gui.session_controller import SessionController
from snapdoc.model import ReportSettings, Step


def _session(tmp_path, n=2):
    folder = session.new_session_dir(tmp_path)
    steps = []
    for i in range(n):
        p = session.save_image(folder, Image.new("RGB", (300 + i, 200), "red"))
        steps.append(Step(str(p), f"caption {i}", f"2026-01-01 10:0{i}:00"))
    return session.Session(folder, ReportSettings(title="T", tester="Ann", watermark_on=True), steps)


def test_round_trip(tmp_path):
    s = _session(tmp_path)
    session.save(s)
    loaded = session.load(s.folder)
    assert loaded.settings == s.settings
    assert [(x.caption, x.captured_at) for x in loaded.steps] == [(x.caption, x.captured_at) for x in s.steps]
    assert [x.image_path for x in loaded.steps] == [x.image_path for x in s.steps]
    assert loaded.missing_files == []


def test_paths_are_relative_so_folder_can_move(tmp_path):
    s = _session(tmp_path)
    session.save(s)
    data = json.loads((s.folder / session.SESSION_FILE).read_text())
    assert all("/" not in st["file"] and "\\" not in st["file"] for st in data["steps"])
    moved = s.folder.rename(tmp_path / "moved")
    assert len(session.load(moved).steps) == 2


def test_images_are_lossless_full_size(tmp_path):
    folder = session.new_session_dir(tmp_path)
    img = Image.effect_noise((1234, 567), 80).convert("RGB")
    p = session.save_image(folder, img)
    with Image.open(p) as back:
        assert back.format == "PNG"
        assert back.size == (1234, 567)
        assert ImageChops.difference(back.convert("RGB"), img).getbbox() is None  # identical pixels


def test_missing_image_is_skipped_and_reported(tmp_path):
    s = _session(tmp_path)
    session.save(s)
    missing = s.steps[0].image_path
    os.remove(missing)
    loaded = session.load(s.folder)
    assert len(loaded.steps) == 1
    assert loaded.missing_files == [Path(missing).name]


def _entries(folder):
    return json.loads((folder / session.SESSION_FILE).read_text(encoding="utf-8"))["steps"]


def _hide_entry(folder, index):
    """Give one saved step data this version doesn't know, then take its screenshot away."""
    p = folder / session.SESSION_FILE
    data = json.loads(p.read_text(encoding="utf-8"))
    entry = data["steps"][index]
    entry["annotations"] = [{"type": "from_the_future", "points": [[1, 2]]}]
    entry["extra"] = {"status": "fail", "expected": "OK", "actual": "Error 500", "new_key": [1]}
    entry["added_later"] = {"keep": True}
    p.write_text(json.dumps(data, indent=2), encoding="utf-8")
    png = folder / entry["file"]
    png.rename(png.with_suffix(".away"))
    return entry, png


def test_missing_step_survives_two_saves(tmp_path):
    s = _session(tmp_path, 3)
    session.save(s)
    # With nothing missing, open + save writes the same bytes as before.
    before = (s.folder / session.SESSION_FILE).read_bytes()
    Document.open(s.folder).save()
    assert (s.folder / session.SESSION_FILE).read_bytes() == before

    entry, _ = _hide_entry(s.folder, 1)
    doc = Document.open(s.folder)
    assert [x.caption for x in doc.steps] == ["caption 0", "caption 2"]
    doc.save()
    doc.save()
    assert _entries(s.folder)[1] == entry
    # Opened again (the file is still missing) and saved twice more.
    again = Document.open(s.folder)
    again.save()
    again.save()
    assert _entries(s.folder)[1] == entry
    assert len(_entries(s.folder)) == 3


def test_missing_step_returns_when_file_returns(tmp_path):
    s = _session(tmp_path, 4)
    session.save(s)
    # Two neighbours and the first step missing: order among hidden entries must hold too.
    hidden = [_hide_entry(s.folder, i) for i in (0, 2, 3)]
    doc = Document.open(s.folder)
    doc.save()
    doc.save()
    for _, png in hidden:
        png.with_suffix(".away").rename(png)
    back = Document.open(s.folder)
    assert [x.caption for x in back.steps] == [f"caption {i}" for i in range(4)]
    assert back.missing_files == []
    assert back.steps[2].extra["actual"] == "Error 500"


def test_hidden_entry_survives_edits(tmp_path):
    s = _session(tmp_path, 4)  # A B hidden D
    session.save(s)
    entry, png = _hide_entry(s.folder, 2)
    doc = Document.open(s.folder)
    a, b, d = doc.ids()
    new = doc.add_image(Image.new("RGB", (20, 20), "blue"), "new")
    doc.reorder([d, new.id, b, a])
    doc.save()
    # It follows the step that was before it (B).
    assert [e["caption"] for e in _entries(s.folder)] == [
        "caption 3",
        "new",
        "caption 1",
        "caption 2",
        "caption 0",
    ]
    doc.remove([b])  # its neighbour goes, so it follows the one before that (A)
    doc.save()
    assert [e["caption"] for e in _entries(s.folder)] == ["caption 3", "new", "caption 0", "caption 2"]
    doc.remove(doc.ids())  # every visible step deleted
    doc.save()
    assert _entries(s.folder) == [entry]
    png.with_suffix(".away").rename(png)
    assert [x.caption for x in Document.open(s.folder).steps] == ["caption 2"]


def test_missing_step_message_says_hidden_but_kept(qtbot, tmp_path):
    s = _session(tmp_path)
    session.save(s)
    os.remove(s.steps[0].image_path)
    parent = QWidget()
    qtbot.addWidget(parent)
    qs = QSettings(str(tmp_path / "qs.ini"), QSettings.Format.IniFormat)
    controller = SessionController(parent, tmp_path, qs)
    messages = []
    controller.status.connect(messages.append)
    controller.load(s.folder)
    assert len(messages) == 1
    assert "hidden" in messages[0] and "kept" in messages[0]
    assert "skipped" not in messages[0]


def test_backup_used_when_main_file_is_damaged(tmp_path):
    s = _session(tmp_path)
    session.save(s)
    s.settings.title = "Second save"
    session.save(s)  # first save becomes the backup
    (s.folder / session.SESSION_FILE).write_text("{ broken json")
    loaded = session.load(s.folder)
    assert loaded.settings.title == "T"


def test_no_session_raises(tmp_path):
    with pytest.raises(session.SessionError):
        session.load(tmp_path)


def test_no_temp_file_left_behind(tmp_path):
    s = _session(tmp_path)
    session.save(s)
    assert not (s.folder / "session.json.tmp").exists()


def test_unknown_settings_keys_are_ignored(tmp_path):
    s = _session(tmp_path)
    session.save(s)
    p = s.folder / session.SESSION_FILE
    data = json.loads(p.read_text())
    data["settings"]["from_the_future"] = 1
    p.write_text(json.dumps(data))
    assert session.load(s.folder).settings.title == "T"


def test_new_session_dirs_are_unique(tmp_path):
    a, b = session.new_session_dir(tmp_path), session.new_session_dir(tmp_path)
    assert a != b and a.is_dir() and b.is_dir()


def test_version_1_files_still_load(tmp_path):
    folder = tmp_path / "old"
    folder.mkdir()
    Image.new("RGB", (10, 10)).save(folder / "a.png")
    (folder / session.SESSION_FILE).write_text(
        json.dumps(
            {
                "app": "SnapDoc",
                "version": 1,
                "settings": {"title": "Old"},
                "steps": [{"file": "a.png", "caption": "c", "captured_at": "t"}],
            }
        )
    )
    loaded = session.load(folder)
    s = loaded.steps[0]
    assert (s.caption, s.annotations, s.operations) == ("c", [], [])
    assert s.id  # a fresh id is assigned
    assert loaded.settings.template == "standard"


def test_extra_round_trip(tmp_path):
    s = _session(tmp_path)
    s.steps[0].extra = {"status": "pass", "expected": "OK", "actual": "OK"}
    session.save(s)
    loaded = session.load(s.folder)
    assert loaded.steps[0].extra == {"status": "pass", "expected": "OK", "actual": "OK"}
    assert loaded.steps[1].extra == {}


def test_old_settings_get_empty_test_case_id(tmp_path):
    assert ReportSettings.from_dict({"title": "Old"}).test_case_id == ""


def test_image_quality_round_trips(tmp_path):
    s = _session(tmp_path)
    s.settings.image_quality = "compact"
    session.save(s)
    assert session.load(s.folder).settings.image_quality == "compact"


def test_old_session_defaults_to_standard():
    assert ReportSettings().image_quality == "standard"
    assert ReportSettings.from_dict({"title": "Old"}).image_quality == "standard"
    assert ReportSettings.from_dict({"image_quality": "nonsense"}).image_quality == "standard"
