# 0002. JSON report format (schema version 1)

- Status: accepted            (proposed → accepted when the owner merges; later "superseded by NNNN")
- Date: 2026-12-02
- Decided by: owner, with the BA agent (grooming of the JSON part of "Export to HTML and JSON", cards 37-39)

## Context
JSON export is for programs, not people: a team's own scripts, dashboards or test-management tools.
SnapDoc stays a capture-and-report tool with no built-in integrations (owner's scope, 2026-12-02);
an open, documented export is how others connect to it. Once another program reads a format,
changing it breaks that program, so the shape needs deciding once, up front. Three questions:

1. **Where do the screenshots go?**
   - *Base64 inside the .json* (like the HTML export). Good: one file. Bad: a 20-step run becomes a
     20-60 MB JSON that most tools load fully into memory; diffs and `jq` become useless; a script
     must decode the images again before it can use or attach them.
   - *An `images/` folder next to the .json* (like the Markdown export). Good: small, readable JSON;
     each PNG can be attached as-is; same layout as Markdown, so one folder serves both. Bad: two
     things to copy (the .json and its folder).
2. **Marks (boxes, highlights, redactions): raw data or burned in?** Raw mark data is SnapDoc's own
   internal format (`session.json` already holds it) and would tie readers to it. Worse, the raw data
   sits next to the *original* screenshot, so exporting it could leak what a redaction hides.
3. **How do readers know the shape?** Without a version field, a reader can't tell an old file
   from a new one.

## Decision
- Screenshots go to **`images/step_NN.png` next to the .json** (same names and folder as Markdown),
  already **rendered** with marks and operations applied (`common.prepared_images`). Paths in the
  JSON are relative, with forward slashes.
- Marks appear only as a **count** (`"marks": 2`); redacted pixels never leave the app.
- The file starts with **`"schema_version": 1`** (an integer). Adding a key is allowed within a
  version; renaming, removing or changing a key's meaning bumps it. Every key below is always present.
- UTF-8, `indent=2`, `ensure_ascii=False` (non-English captions stay readable), keys in the order below.
- **The JSON says no more than the visible report** (privacy): no host name or user name
  (`env_info` never reads them), no file system paths (so no `logo_path` and no original
  `image_path`), and `captured_at` is null when the report hides timestamps.
- Layout-only settings (`cover_page`, `table_of_contents`, `steps_per_page`, logo, `page_numbers`)
  are left out: they change how a page looks, not what was tested, so a machine reader has no use for them.

```json
{
  "schema_version": 1,
  "generator": {"name": "SnapDoc", "version": "0.3.0"},
  "generated_at": "2026-12-02T10:15:00+01:00",
  "report": {
    "title": "Checkout flow", "test_case_id": "TC-104", "tester": "Sam Tester",
    "environment": "Chrome / Staging", "description": "", "template": "standard",
    "header": "ACME QA", "footer": "Internal use", "watermark": "DRAFT"
  },
  "system": {"operating_system": "Windows 11", "screens": "1 screen: 1920x1080", "snapdoc": "0.3.0 (Python 3.12.1)"},
  "summary": {"steps": 3, "passed": 1, "failed": 1, "blocked": 0, "not_set": 1},
  "steps": [
    {
      "number": 1, "id": "a1b2c3", "caption": "Open the login page", "heading": "Step 1: Open the login page",
      "captured_at": "2026-01-01 10:00:00", "status": "pass", "expected": "Login form shown",
      "actual": null, "marks": 2, "image": "images/step_01.png"
    }
  ]
}
```
Field rules: text from the report settings is `""` when empty; `watermark` is the text, or null when
the watermark is off; `system` is `{}` when "include environment info" is off, and its keys are the
`env_info.env_rows()` labels in snake_case; `status` is `"pass"`/`"fail"`/`"blocked"` or null;
`expected`/`actual` are null when blank; `generated_at` is ISO 8601 with the local UTC offset.

## Consequences
- Any reader can rely on `schema_version` 1 and the key list above.
- Renaming an `env_info` label changes a `system` key: treat it as a schema change.
- A shared "write step images" helper for Markdown and JSON is a possible later refactor; card 37
  doesn't touch `markdown_export.py`, so it stays a one-file change.
- No JSON Schema file (json-schema.org) yet: this ADR is the contract. Add one if users ask for it.

## Amendment 2026-12-28: each report has its own images folder (card 120)
Markdown and JSON no longer share one `images/` folder. A second report saved in the same place
replaced the first one's screenshots, so an older report showed another test's evidence.

- Screenshots go to **`<report file name>_<format>_images/step_NN.png`** next to the report, for
  example `Login test_json_images/step_01.png` for `Login test.json` (`export/images_folder.py`).
  Names over 100 bytes are shortened and get a fingerprint; a file without the usual extension gets
  `<whole file name>_images_<format>`. Read the folder from `image`; don't build it yourself.
- `image` is still a relative path with forward slashes, so **`schema_version` stays 1**. It is a
  plain file path, not percent-encoded (Markdown links are). It contains the report's file name,
  which the reader of the file already has; no parent folders are written.
- Exporting again removes only files named exactly `step_<digits>.png` from that report's own
  folder. Old `images/` folders are never touched, because older reports link to them.
- This replaces the folder named in "Decision" and in the example above. The "one folder serves
  both" benefit in "Context" no longer applies.

