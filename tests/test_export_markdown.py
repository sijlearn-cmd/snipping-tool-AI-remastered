"""Markdown export: a .md file plus an images/ folder with one PNG per step."""

import re

from snapdoc.export import export, export_markdown
from snapdoc.export.markdown_export import md_text


def _build(tmp_path, steps, settings):
    out = tmp_path / "report.md"
    export_markdown(steps, settings, str(out))
    return out.read_text(encoding="utf-8")


def test_file_and_captions(tmp_path, sample_steps, settings):
    md = _build(tmp_path, sample_steps, settings)
    assert md.startswith("_ACME QA_")
    for text in (
        "# Checkout flow",
        "## Step 1: Open the login page",
        "## Step 3",
        "Sam Tester",
        "Internal use",
    ):
        assert text in md


def test_images_linked_and_saved(tmp_path, sample_steps, settings):
    md = _build(tmp_path, sample_steps, settings)
    links = re.findall(r"!\[Step \d+\]\((images/step_\d\d\.png)\)", md)
    assert links == ["images/step_01.png", "images/step_02.png", "images/step_03.png"]
    for link in links:
        assert (tmp_path / link).read_bytes().startswith(b"\x89PNG")


def test_old_images_removed(tmp_path, sample_steps, settings):
    _build(tmp_path, sample_steps, settings)
    _build(tmp_path, sample_steps[:1], settings)
    assert sorted(p.name for p in (tmp_path / "images").iterdir()) == ["step_01.png"]


def test_user_text_is_escaped(tmp_path, sample_steps, settings):
    sample_steps[0].caption = "<script>alert(1)</script> *bold* [x](y)"
    md = _build(tmp_path, sample_steps, settings)
    assert "<script>" not in md
    assert r"&lt;script&gt;alert(1)&lt;/script&gt; \*bold\* \[x\](y)" in md


def test_md_text_single_line():
    assert md_text("a\nb | c") == r"a b \| c"


def test_registered(tmp_path, sample_steps, settings):
    out = tmp_path / "r.md"
    assert export("md", sample_steps, settings, str(out)) == str(out)
    assert out.exists()
