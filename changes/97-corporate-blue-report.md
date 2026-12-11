## Changelog
- **Navy and sky report template:** a new "Navy and sky (Letter)" template with navy headings and brand-blue table borders, for Word, PDF and HTML reports.

## Learning
Templates are data (card 97)
A new report look is one new entry in `export/templates.py`; the exporters already read every colour from the template, so no exporter code changed. Older builds that don't know the template id fall back to Standard.
