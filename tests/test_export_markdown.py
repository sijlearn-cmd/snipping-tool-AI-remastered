"""Markdown export: a .md file plus its own images folder with one PNG per step."""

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
    links = re.findall(r"!\[Step \d+\]\((report_md_images/step_\d\d\.png)\)", md)
    assert links == [f"report_md_images/step_0{i}.png" for i in (1, 2, 3)]
    for link in links:
        assert (tmp_path / link).read_bytes().startswith(b"\x89PNG")


def test_old_images_removed(tmp_path, sample_steps, settings):
    _build(tmp_path, sample_steps, settings)
    _build(tmp_path, sample_steps[:1], settings)
    assert sorted(p.name for p in (tmp_path / "report_md_images").iterdir()) == ["step_01.png"]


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


def _section(md, i):
    """One step's part of the file: from its heading to the next heading or the footer."""
    return re.search(rf"^## Step {i}\b.*?(?=^## |^---$)", md, re.S | re.M).group(0)


def test_step_status_and_notes(tmp_path, sample_steps, settings):
    sample_steps[0].extra = {"status": "fail", "expected": "Login works", "actual": "Error 500"}
    section = _section(_build(tmp_path, sample_steps, settings), 1)
    wanted = [
        "## Step 1",
        "**FAIL**",
        "**Expected:** Login works",
        "**Actual:** Error 500",
        "_Captured ",
        "![Step 1]",
    ]
    positions = [section.index(text) for text in wanted]
    assert positions == sorted(positions)  # same order as Word and PDF


def test_no_status_step_unchanged(tmp_path, sample_steps, settings):
    sample_steps[0].extra = {"status": "unknown", "expected": "  ", "actual": ""}
    assert _section(_build(tmp_path, sample_steps, settings), 1) == (
        "## Step 1: Open the login page\n\n_Captured 2026-01-01 10:00:00_\n\n![Step 1](report_md_images/step_01.png)\n\n"
    )


def test_multiline_note(tmp_path, sample_steps, settings):
    sample_steps[0].extra = {"actual": "first line\r\nsecond line\n\n    third line"}
    section = _section(_build(tmp_path, sample_steps, settings), 1)
    # A blank line between them, or Markdown would join them into one paragraph.
    assert "**Actual:** first line\n\nsecond line\n\nthird line\n\n" in section


def test_note_is_escaped(tmp_path, sample_steps, settings):
    log = [
        "<script>alert(1)</script> *bold* [x](y)",
        "- dash",
        "+ plus",
        "1. one",
        "2) two",
        "= equals",
        "> quote",
        "~~~",
        "---",
        "# hash",
        "```",
    ]
    sample_steps[0].extra = {"actual": "\n".join(log)}
    md = _build(tmp_path, sample_steps, settings)
    assert "<script>" not in md
    shown = [
        r"&lt;script&gt;alert(1)&lt;/script&gt; \*bold\* \[x\](y)",
        r"\- dash",
        r"\+ plus",
        r"1\. one",
        r"2\) two",
        r"\= equals",
        "&gt; quote",
        r"\~\~\~",
        r"\---",
        r"\# hash",
        r"\`\`\`",
    ]
    assert "\n\n".join(shown) in md
