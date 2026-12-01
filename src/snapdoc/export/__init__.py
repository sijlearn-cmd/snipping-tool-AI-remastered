"""Report export. Import from here: `from snapdoc.export import export_docx, export_pdf, export_html`.

Nothing in this package imports Qt, so it runs in scripts, CI and tests
without a screen.
"""

from snapdoc.export.docx_export import export_docx
from snapdoc.export.html_export import export_html
from snapdoc.export.markdown_export import export_markdown
from snapdoc.export.pdf_export import export_pdf

EXPORTERS = {"docx": export_docx, "pdf": export_pdf, "html": export_html, "md": export_markdown}


def export(kind: str, steps, settings, out_path: str, template=None) -> str:
    """Export in the given format ("docx", "pdf", "html" or "md"). template=None uses settings.template."""
    try:
        fn = EXPORTERS[kind]
    except KeyError:
        raise ValueError(f"Unknown export format: {kind!r}") from None
    return fn(steps, settings, out_path, template)


__all__ = ["export", "export_docx", "export_pdf", "export_html", "export_markdown", "EXPORTERS"]
