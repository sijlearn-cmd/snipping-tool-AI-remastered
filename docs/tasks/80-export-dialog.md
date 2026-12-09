# 80 · Export dialog with a page sketch

role: frontend
depends: 79
size: M

**Story:** As a tester, I want one Export dialog with the format, the report options and a small picture of the page, so that I set up the report when I export it instead of keeping a big form open all the time.
**Role:** frontend · **Size:** M · **Depends on:** 79 · **Roadmap item:** Modern feel: custom hotkeys, post-capture quick bar and mini mode, settings moved into Export, layout fixes (Round 10, U2)

**Why:** [SHAREX_GAP_ANALYSIS.md](../SHAREX_GAP_ANALYSIS.md) §5 U2 and owner's answer §8 #3. Card 81 opens this dialog from Export; card 82 removes the side panel.

**How (our own choice; the developer may change details, not the criteria):**
- New `src/snapdoc/export/page_sketch.py` (no Qt): `sketch(template, settings, first_page=True) -> list[Box]` with boxes for header, footer (page number), cover title, screenshot slot(s) (1 or 2 per page), caption and the watermark band, in page fractions (0-1) from the template's page size, orientation and margins. Pure, tested.
- New `src/snapdoc/gui/export_dialog.py`: `ExportDialog(settings, templates, kind)` with a format list (`export_flow.FORMATS`), `ReportForm(sections={"report"})`, and a sketch widget that paints `sketch(...)` with theme tokens and repaints on `changed`. `result() -> tuple[str, ReportSettings]`. Not wired into Export yet.

## Acceptance criteria
- [x] Given A4 portrait and 2 screenshots per page, when `sketch` runs, then it returns two screenshot slots inside the margins, one above the other, and a header and footer.
- [x] Given the watermark off, then there is no watermark box; given cover page on and `first_page=True`, then the sketch shows the cover layout.
- [x] Given the dialog, when the tester switches to Landscape (template) or ticks Watermark, then the sketch repaints with the new layout.
- [x] Given the dialog with Word selected, when OK, then `result()` returns `"docx"` and settings with the edited fields; Cancel returns nothing.
- [x] Given Markdown or JSON selected, then layout-only options (per page, cover, watermark, quality) are disabled with a tooltip saying they apply to Word, PDF and HTML.
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/gui/report_form.py
- src/snapdoc/export/templates.py (`ReportTemplate` fields only)
- src/snapdoc/gui/export_flow.py (`FORMATS` only)
- src/snapdoc/model.py (`ReportSettings`)

## Files to change
- src/snapdoc/export/page_sketch.py (new)
- src/snapdoc/gui/export_dialog.py (new)
- tests/test_page_sketch.py (new)
- tests/test_export_dialog.py (new)

## Tests to add
- `tests/test_page_sketch.py`: `test_two_per_page_slots`, `test_watermark_and_cover`, `test_landscape_ratio`; `tests/test_export_dialog.py`: `test_sketch_repaints_on_change`, `test_result_kind_and_settings`, `test_cancel`, `test_text_formats_disable_layout`

## Ready-to-paste prompt
```
Do card 80 (docs/tasks/80-export-dialog.md). Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/80-export-dialog.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: Export dialog with a page sketch (card 80)".
```
