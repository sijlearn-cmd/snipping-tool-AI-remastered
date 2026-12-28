"""Each Markdown / JSON report has its own images folder (card 120)."""

import json
import re
from pathlib import Path
from urllib.parse import unquote

import pytest

from snapdoc.export import export_json, export_markdown
from snapdoc.model import ReportSettings, Step

ROOT = Path(__file__).resolve().parent.parent
LINK = re.compile(r"^!\[Step \d+\]\((.*)\)$", re.M)


@pytest.fixture
def make_steps(make_png):
    """Steps whose screenshots differ by `tag`, so we can tell whose picture a link opens."""

    def _make(tag, count=2):
        colors = {"a": (200, 30, 30), "b": (30, 160, 30)}
        return [
            Step(make_png(f"src_{tag}_{i}.png", size=(300, 200), label=f"{tag}{i}", color=colors[tag]))
            for i in range(count)
        ]

    return _make


def _md(out, steps):
    export_markdown(steps, ReportSettings(), str(out))


def _json(out, steps):
    export_json(steps, ReportSettings(), str(out))


def _links(out):
    """The image paths a report points to, decoded to real file names."""
    if out.suffix == ".json":
        return [s["image"] for s in json.loads(out.read_text(encoding="utf-8"))["steps"]]
    links = LINK.findall(out.read_text(encoding="utf-8"))
    for link in links:
        assert not set(link) & set(" ()[]<>#?\\"), link  # any of these can break a Markdown link
    return [unquote(link) for link in links]


def _shows_own(out, steps):
    links = _links(out)
    assert len(links) == len(steps)
    for link, step in zip(links, steps, strict=True):
        assert (out.parent / link).read_bytes() == Path(step.image_path).read_bytes()


def test_two_reports_keep_their_own_images(tmp_path, make_steps):
    a, b = make_steps("a"), make_steps("b")
    _md(tmp_path / "A.md", a)
    _md(tmp_path / "B.md", b)
    _shows_own(tmp_path / "A.md", a)
    _shows_own(tmp_path / "B.md", b)


def test_markdown_and_json_same_name(tmp_path, make_steps):
    a, b = make_steps("a"), make_steps("b")
    _md(tmp_path / "run.md", a)
    _json(tmp_path / "run.json", b)
    _shows_own(tmp_path / "run.md", a)
    _shows_own(tmp_path / "run.json", b)
    _md(tmp_path / "run.md", a[:1])  # and the other way round
    _shows_own(tmp_path / "run.json", b)


@pytest.mark.parametrize("write, ext", [(_md, "md"), (_json, "json")])
def test_reexport_removes_only_own_extra_images(write, ext, tmp_path, make_steps):
    a, b = make_steps("a", 3), make_steps("b", 3)
    write(tmp_path / f"A.{ext}", a)
    write(tmp_path / f"B.{ext}", b)
    write(tmp_path / f"A.{ext}", a[:1])
    assert [p.name for p in (tmp_path / f"A_{ext}_images").iterdir()] == ["step_01.png"]
    _shows_own(tmp_path / f"B.{ext}", b)


@pytest.mark.parametrize("write, ext", [(_md, "md"), (_json, "json")])
def test_user_files_and_old_images_folder_untouched(write, ext, tmp_path, make_steps):
    mine = tmp_path / f"A_{ext}_images"
    keep = [
        mine / "step_logo.png",
        mine / "step_1_old.png",
        mine / "step_.png",
        mine / "my step_01.png",
        mine / "step_01.png.bak",
        tmp_path / "images" / "step_01.png",  # an older report's folder
        tmp_path / "images" / "step_09.png",
    ]
    for path in keep:
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(b"user data")
    (mine / "step_07.png").mkdir()  # a folder, not a picture of ours
    write(tmp_path / f"A.{ext}", make_steps("a", 2))
    write(tmp_path / f"A.{ext}", make_steps("a", 1))
    for path in keep:
        assert path.read_bytes() == b"user data", path
    assert (mine / "step_07.png").is_dir()


ODD_NAMES = [
    "Login test",
    "Login (v2) [final]",
    "Prüfung é 日本語",
    "100% done #1 & more",
    "a%20b",
    "x" * 240,
    "é" * 110,
]


@pytest.mark.parametrize("name", ODD_NAMES, ids=range(len(ODD_NAMES)))
@pytest.mark.parametrize("write, ext", [(_md, "md"), (_json, "json")])
def test_links_resolve_for_odd_names(write, ext, name, tmp_path, make_steps):
    steps = make_steps("a")
    out = tmp_path / f"{name}.{ext}"
    write(out, steps)
    _shows_own(out, steps)
    for link in _links(out):
        folder, file = link.split("/")  # relative, forward slash, one level
        assert folder.endswith(f"_{ext}_images") and file.startswith("step_")


@pytest.mark.parametrize(
    "one, two",
    [
        ("a b.md", "a_b.md"),
        ("a(1).md", "a[1].md"),
        ("Report.md", "report 2.md"),
        ("x" * 200 + "1.md", "x" * 200 + "2.md"),
        ("report.md", "report"),
        ("report.md", "report.MD"),
        ("report.md", "report.markdown"),
        ("report.out.md", "report.out"),
    ],
)
def test_different_names_never_share_a_folder(one, two):
    from snapdoc.export.images_folder import images_folder_name

    first = images_folder_name(Path(one), "md")
    second = images_folder_name(Path(two), "md")
    assert first.casefold() != second.casefold()  # Windows ignores case


@pytest.mark.parametrize("name", ["x" * 250, "é" * 120, "日" * 80, "CON", "report ", "report."])
def test_folder_name_is_legal(name):
    from snapdoc.export.images_folder import images_folder_name

    folder = images_folder_name(Path(f"{name}.md"), "md")
    assert len(folder.encode("utf-8")) <= 140
    assert folder.endswith("_md_images")
    assert folder.split(".")[0].upper() != "CON"


def test_docs_describe_the_new_folder():
    guide = (ROOT / "docs" / "USER_GUIDE.md").read_text(encoding="utf-8")
    adr = (ROOT / "docs" / "adr" / "0002-json-report-format.md").read_text(encoding="utf-8")
    assert "_md_images" in guide and "_json_images" in guide
    assert "Amendment 2026-12-28" in adr and "_json_images" in adr
