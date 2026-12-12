"""A caption's source (card 112) lives in the session only: no export may carry it."""

import zipfile

import pytest
from PIL import Image

from snapdoc.document import Document
from snapdoc.export import export

NAME = "Zq Hidden Control 7"


def _text_of(path, kind) -> str:
    if kind == "docx":
        with zipfile.ZipFile(path) as z:
            return "".join(z.read(n).decode("utf-8", "ignore") for n in z.namelist() if n.endswith(".xml"))
    if kind == "pdf":
        from pypdf import PdfReader

        return "\n".join(p.extract_text() for p in PdfReader(path).pages)
    return path.read_text(encoding="utf-8")


@pytest.mark.parametrize("kind", ["docx", "pdf", "html", "md", "json"])
def test_caption_source_never_exported(tmp_path, kind):
    d = Document.new(tmp_path)
    d.add_image(Image.new("RGB", (80, 60), "white"), "Click the button", {"kind": "button", "name": NAME})
    out = tmp_path / f"report.{kind}"
    export(kind, d.steps, d.settings, str(out))
    text = _text_of(out, kind)
    assert "Click the button" in text  # the caption itself still shows
    assert NAME not in text
    assert "caption_source" not in text
