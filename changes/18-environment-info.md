# Card 18 · Environment details in the report

## Changelog line (for CHANGELOG.md)
- Reports now list OS, screen sizes and SnapDoc/Python version in the summary table
  (setting "Include OS, screens and SnapDoc version", on by default; no host or user name).

## Learning notes (for LEARNING.md)
- **No-Qt helper module:** `env_info.py` only gathers facts, so it can be tested without a window.
- **Privacy by design:** only `platform.system()`/`release()` are used, never `platform.node()` (host name).
- **Graceful failure:** if the monitor query fails, that row is simply left out instead of crashing the export.
- **Backwards-compatible settings:** `ReportSettings.from_dict` ignores missing keys, so old sessions get the default `True`.
