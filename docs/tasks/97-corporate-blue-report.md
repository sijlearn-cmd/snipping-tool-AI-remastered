# 97 · "Navy and sky" report template

role: data
depends: —
size: S

**Story:** As a tester sending evidence to a team with a blue brand (our example: Spectrum), I want a report template with navy headings and brand-blue tables, so that the Word, PDF and HTML reports match the company's documents.
**Role:** data · **Size:** S · **Depends on:** — · **Roadmap item:** Round 11: owner feedback (point 2)

**Why:** [OWNER_FEEDBACK_2026-12-10.md](../OWNER_FEEDBACK_2026-12-10.md) §2. Templates are data (`export/templates.py`, CLAUDE.md design rule), so this is one new entry, no exporter change. Name (owner decision 2026-12-10): "Navy and sky (Letter)", generic, no Spectrum name or logo.

**How (our own choice; the developer may change details, not the criteria):**
- `BUILTIN` gets `replace(STANDARD, id="navy_sky", name="Navy and sky (Letter)", accent="#003057", table_fill="#E6F4FB", table_border="#0076BC", muted="#5C5D60")`. Status colours stay (green/red/amber carry meaning, not brand).
- Headings in navy (13.5 : 1 on white); table border in logo blue (decorative, ≥ 3 : 1); muted header/footer text `#5C5D60` (6.6 : 1).
- No logo is bundled; the existing report logo setting (card 28) holds the tester's own file.
- Check the sample: `python scripts/make_sample_report.py sample-report` with the new template, and look at the PDF (LibreOffice for the Word file, CLAUDE.md gotcha).

## Acceptance criteria
- [x] Given the Export dialog's Template list, then "Navy and sky (Letter)" is offered.
- [x] Given that template, when exporting Word, PDF and HTML, then headings use `#003057` and the summary table uses the blue fill and border (checked in the exported files).
- [x] Given the template's colours, then `accent` and `muted` on white are ≥ 4.5 : 1 (test with `colours.contrast_ratio`).
- [x] Error case: given a saved session whose template id is "navy_sky" opened in an older build, then it falls back to Standard (existing `get()` rule; no new code, but a test pins it).
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/export/templates.py
- src/snapdoc/colours.py (`contrast_ratio` only)

## Files to change
- src/snapdoc/export/templates.py
- tests/test_templates.py

## Tests to add
- `tests/test_templates.py`: `test_navy_sky_template_listed`, `test_navy_sky_contrast`, `test_unknown_template_falls_back`; one export smoke test that the docx/pdf heading colour is the template accent (reuse existing helpers).

## Ready-to-paste prompt
```
Do card 97 (docs/tasks/97-corporate-blue-report.md). Follow CLAUDE.md and the playbook, and use the developer agent (data role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/97-corporate-blue-report.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: Navy and sky report template (card 97)".
```
