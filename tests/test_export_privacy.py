"""What stays on the PC: the caption source is session data only, never written into a report."""

import zipfile

import pytest
from PIL import Image

from snapdoc.document import Document
from snapdoc.export import export
from snapdoc.model import CAPTION_SOURCE_KEY

NAME = "Add to Cart"


def _text_of(path, kind: str) -> str:
    """All readable text of an exported file (PDF text is compressed, so check its raw bytes too)."""
    if kind == "docx":
        with zipfile.ZipFile(path) as z:
            return "".join(z.read(n).decode("utf-8", "ignore") for n in z.namelist() if n.endswith(".xml"))
    return path.read_bytes().decode("latin-1")


@pytest.mark.parametrize("kind", ["docx", "pdf", "html", "md", "json"])
def test_caption_source_never_exported(tmp_path, kind):
    d = Document.new(tmp_path / "s")
    # The caption does not show the control name, so the name may appear nowhere.
    step = d.add_image(
        Image.new("RGB", (60, 40), "white"), "Open the basket", {"kind": "button", "name": NAME}
    )
    assert d.caption_source(step.id) is not None
    out = tmp_path / f"report.{kind}"
    export(kind, d.steps, d.settings, str(out))
    text = _text_of(out, kind)
    assert "caption_source" not in text
    assert CAPTION_SOURCE_KEY not in text
    assert NAME not in text
