"""JSON export: a .json file (ADR 0002, schema version 1) plus its own images folder."""

import json

import pytest

from snapdoc import __version__
from snapdoc.export import EXPORTERS, export, export_json
from snapdoc.imaging.annotations import Box

TOP_KEYS = ["schema_version", "generator", "generated_at", "report", "system", "summary", "steps"]


def _build(tmp_path, steps, settings, name="report.json"):
    out = tmp_path / name
    export_json(steps, settings, str(out))
    return json.loads(out.read_text(encoding="utf-8"))


def test_schema_version_and_top_level_keys(tmp_path, sample_steps, settings):
    out = tmp_path / "report.json"
    export("json", sample_steps, settings, str(out))
    text = out.read_text(encoding="utf-8")
    data = json.loads(text)
    assert list(data) == TOP_KEYS
    assert text.lstrip().split("\n")[1].strip() == '"schema_version": 1,'
    assert data["generator"] == {"name": "SnapDoc", "version": __version__}
    assert list(data["report"]) == [
        "title",
        "test_case_id",
        "tester",
        "environment",
        "description",
        "template",
        "header",
        "footer",
        "watermark",
    ]
    assert data["report"]["title"] == "Checkout flow"
    assert data["report"]["watermark"] is None  # watermark is off by default
    assert data["generated_at"][:4].isdigit()


def test_images_written_and_linked(tmp_path, sample_steps, settings):
    data = _build(tmp_path, sample_steps, settings)
    links = [s["image"] for s in data["steps"]]
    assert links == [f"report_json_images/step_0{i}.png" for i in (1, 2, 3)]
    for link in links:
        assert (tmp_path / link).read_bytes().startswith(b"\x89PNG")
    assert [s["number"] for s in data["steps"]] == [1, 2, 3]
    assert data["steps"][0]["id"] == sample_steps[0].id


def test_step_without_caption(tmp_path, sample_steps, settings):
    data = _build(tmp_path, sample_steps, settings)
    assert data["steps"][2]["caption"] == ""
    assert data["steps"][2]["heading"] == "Step 3"
    assert data["steps"][0]["heading"] == "Step 1: Open the login page"


def test_status_notes_and_summary(tmp_path, sample_steps, settings):
    sample_steps[0].extra = {"status": "fail", "expected": "Form shown", "actual": "Error page"}
    sample_steps[1].extra = {"status": "pass", "expected": "  "}
    data = _build(tmp_path, sample_steps, settings)
    first, second, third = data["steps"]
    assert (first["status"], first["expected"], first["actual"]) == ("fail", "Form shown", "Error page")
    assert (second["status"], second["expected"], second["actual"]) == ("pass", None, None)
    assert (third["status"], third["expected"], third["actual"]) == (None, None, None)
    assert data["summary"] == {"steps": 3, "passed": 1, "failed": 1, "blocked": 0, "not_set": 1}


def test_marks_counted_image_rendered(tmp_path, sample_steps, settings):
    sample_steps[0].annotations.append(Box(10, 10, 200, 200))
    text_out = tmp_path / "report.json"
    export_json(sample_steps, settings, str(text_out))
    text = text_out.read_text(encoding="utf-8")
    data = json.loads(text)
    assert data["steps"][0]["marks"] == 1
    assert data["steps"][1]["marks"] == 0
    assert (tmp_path / "report_json_images/step_01.png").read_bytes() != open(
        sample_steps[0].image_path, "rb"
    ).read()
    assert sample_steps[0].image_path not in text
    assert "annotations" not in text
    assert '"x"' not in text


def test_non_ascii_round_trip(tmp_path, sample_steps, settings):
    caption = 'Café — 日本語 ✓ "quoted" <b>'
    sample_steps[0].caption = caption
    out = tmp_path / "report.json"
    export_json(sample_steps, settings, str(out))
    raw = out.read_bytes()
    text = raw.decode("utf-8")
    assert "\\u" not in text
    assert "Café — 日本語 ✓" in text
    assert json.loads(text)["steps"][0]["caption"] == caption


def test_no_steps(tmp_path, settings):
    data = _build(tmp_path, [], settings)
    assert data["steps"] == []
    assert data["summary"] == {"steps": 0, "passed": 0, "failed": 0, "blocked": 0, "not_set": 0}
    assert not (tmp_path / "report_json_images").exists()


def test_privacy_env_off_and_timestamps_off(tmp_path, sample_steps, settings):
    settings.include_env_info = False
    settings.show_timestamps = False
    data = _build(tmp_path, sample_steps, settings)
    assert data["system"] == {}
    assert all(s["captured_at"] is None for s in data["steps"])

    settings.include_env_info = True
    settings.show_timestamps = True
    data = _build(tmp_path, sample_steps, settings)
    assert set(data["system"]) <= {"operating_system", "screens", "snapdoc"}
    assert "operating_system" in data["system"]
    assert data["steps"][0]["captured_at"] == "2026-01-01 10:00:00"
    import getpass
    import platform

    blob = json.dumps(data)
    assert platform.node() not in blob or not platform.node()
    assert getpass.getuser() not in data["system"].values()


def test_old_images_removed(tmp_path, sample_steps, settings):
    many = sample_steps * 2  # 6 steps
    _build(tmp_path, many[:5], settings)
    assert len(list((tmp_path / "report_json_images").glob("step_*.png"))) == 5
    _build(tmp_path, sample_steps[:2], settings)
    assert sorted(p.name for p in (tmp_path / "report_json_images").iterdir()) == [
        "step_01.png",
        "step_02.png",
    ]


def test_unwritable_output_raises_and_leaves_no_file(tmp_path, sample_steps, settings):
    blocker = tmp_path / "blocker"
    blocker.write_text("i am a file")
    with pytest.raises(OSError):
        export_json(sample_steps, settings, str(blocker / "report.json"))
    assert blocker.read_text() == "i am a file"
    assert list(tmp_path.glob("**/*.json")) == []
    assert list(tmp_path.glob("**/*.tmp")) == []


def test_registered(tmp_path, sample_steps, settings):
    out = tmp_path / "r.json"
    assert "json" in EXPORTERS
    assert export("json", sample_steps, settings, str(out)) == str(out)
    assert out.exists()
