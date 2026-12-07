"""Session storage: save, load, backups and damaged files."""

import json
import os
from pathlib import Path

import pytest
from PIL import Image, ImageChops

from snapdoc import session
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
