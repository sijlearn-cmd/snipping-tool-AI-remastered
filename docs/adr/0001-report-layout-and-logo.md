# 0001. Where report layout choices and the logo live

- Status: proposed            (proposed → accepted when the owner merges; later "superseded by NNNN")
- Date: 2026-12-02
- Decided by: owner, with the BA agent (grooming of the "Report templates" epic, cards 28-36)

## Context
The epic adds a logo, a cover page, two screenshots per page and a table of contents to the
Word and PDF reports. We must decide where each setting is stored, because the session file
format and the template JSON format are hard to change later.

- **All on `ReportTemplate`** (what the ARCHITECTURE.md recipe hinted at). Good: one place for looks.
  Bad: a tester who wants "2 per page for this long run" must edit a JSON template; there is no
  template editor in the app (an idea, not planned).
- **All on `ReportSettings`** (per report, saved in session.json). Good: a checkbox in the settings
  panel. Bad: a company logo would be picked again for every session, and teams can't share it.
- **Logo bytes inside the session folder.** Good: a session copied to another PC keeps its logo.
  Bad: a new file to manage, copy and clean up; more than this epic needs.

## Decision
We will store **per-report layout choices on `ReportSettings`** (`cover_page`, `table_of_contents`,
`steps_per_page` = 1 or 2) and the **brand on `ReportTemplate`** (`logo` path, `logo_height_in`,
`cover_logo_height_in`, `pair_gap_in`), with an optional per-report override
`ReportSettings.logo_path`. The effective logo is `settings.logo_path or template.logo`.
Only the **path** is stored, never the image bytes. A relative `logo` in a user template JSON is
resolved against that JSON file's folder when the template is loaded.

## Consequences
- session.json keeps format version 2: new fields have defaults and `ReportSettings.from_dict`
  already ignores unknown keys, so old and new files load both ways.
- A missing or unreadable logo never fails an export: the report is written without it and a
  warning is logged (a session moved to another PC simply loses its logo).
- Layout numbers (logo heights, the gap between two screenshots) stay in the template, so
  exporters still contain no layout numbers (ARCHITECTURE.md rule 4).
- Markdown ignores all four features (plain text). HTML gets the logo and a linked contents list;
  a cover page and "2 per page" have no meaning on a scrolling web page.
- Cards: 28 (data + helpers), 29-35 (exporters), 36 (settings panel).
- Revisit if testers start sharing session folders between PCs: then copy the logo into the session.
