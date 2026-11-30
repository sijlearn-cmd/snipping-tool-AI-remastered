"""Report export. Import from here: `from snapdoc.export import export_docx, export_pdf`.

Nothing in this package imports Qt, so it runs in scripts, CI and tests
without a screen.
"""

from snapdoc.export.docx_export import export_docx
from snapdoc.export.pdf_export import export_pdf

EXPORTERS = {"docx": export_docx, "pdf": export_pdf}


def export(kind: str, steps, settings, out_path: str, template=None) -> str:
    """Export in the given format ("docx" or "pdf"). template=None uses settings.template."""
    try:
        fn = EXPORTERS[kind]
    except KeyError:
        raise ValueError(f"Unknown export format: {kind!r}") from None
    return fn(steps, settings, out_path, template)


__all__ = ["export", "export_docx", "export_pdf", "EXPORTERS"]
