## Changelog
- **snapdoc-report --format:** the folder-to-report command now accepts `--format docx|pdf|html|md|json` (every exporter); `--pdf` still works and cannot be combined with `--format`.

## Learning
Mutually exclusive options (card 39)
argparse's `add_mutually_exclusive_group()` makes two flags refuse to run together, and `choices=` lists the valid values in the error message. Reading the choices from the `EXPORTERS` registry means a new export format shows up in the CLI automatically.
