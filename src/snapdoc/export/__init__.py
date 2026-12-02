"""Report export. Import from here: `from snapdoc.export import export_docx, export_pdf, export_html, export_json`.

Nothing in this package imports Qt, so it runs in scripts, CI and tests
without a screen.
"""

from snapdoc.export.docx_export import export_docx
from snapdoc.export.html_export import export_html
from snapdoc.export.json_export import export_json
from snapdoc.export.markdown_export import export_markdown
from snapdoc.export.pdf_export import export_pdf

EXPORTERS = {
    "docx": export_docx,
    "pdf": export_pdf,
    "html": export_html,
    "md": export_markdown,
    "json": export_json,
}


def export(kind: str, steps, settings, out_path: str, template=None) -> str:
    """Export in the given format ("docx", "pdf", "html", "md" or "json"). template=None uses settings.template."""
    try:
        fn = EXPORTERS[kind]
    except KeyError:
        raise ValueError(f"Unknown export format: {kind!r}") from None
    return fn(steps, settings, out_path, template)


__all__ = [
    "export",
    "export_docx",
    "export_pdf",
    "export_html",
    "export_markdown",
    "export_json",
    "EXPORTERS",
]
