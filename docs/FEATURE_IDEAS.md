# Feature ideas

Researched December 2026 from Snagit, ShareX, Greenshot, Windows Snipping Tool, Microsoft Steps Recorder, Scribe and Tango.
Same table as a spreadsheet: [`feature_ideas.csv`](feature_ideas.csv) (opens in Excel).
**Newer (2026-12-09):** ShareX 22 feature-by-feature gap analysis, market snapshot, 12 ranked gaps with "build it
better" designs and a UI review: [SHAREX_GAP_ANALYSIS.md](SHAREX_GAP_ANALYSIS.md).

Effort is for SnapDoc (PySide6 + Pillow): **S** ≈ one small session, **M** ≈ one or two, **L** = needs splitting or new dependencies.

| feature | seen in | value for test evidence | effort S/M/L | recommended |
|---|---|---|---|---|
| Rectangle / ellipse shapes | Snagit, ShareX, Greenshot, Snipping Tool | Point at the defect | S | rectangle done (Box, 0.3.0); ellipse – card 05 |
| Arrow / line | Snagit, ShareX, Greenshot | Direct the reader's eye | S | yes – card 05 |
| Highlighter | Snagit, ShareX, Greenshot, Snipping Tool | Mark key values | S | done (Highlight, 0.3.0) |
| Numbered step badge | Snagit (Step), ShareX (Step), Greenshot (counter) | Refer to sub-steps in a caption | S | yes – card 07 |
| Text label / callout | Snagit, ShareX, Greenshot | Explain inline | S | yes – card 07 |
| Blur / pixelate redact | Snagit, ShareX, Greenshot, Scribe, Tango | Hide personal data and secrets | S | yes – card 08 |
| Annotation colour picker + recent colours | Snagit, ShareX, Greenshot | Fast, consistent markup | S | yes – cards 06, 10 |
| Undo / redo | All editors | Safe editing | M | yes – card 11 (marks); steps: roadmap idea |
| Zoom & pan in preview | Snagit, ShareX, Greenshot | Check small details | S | yes – card 01 |
| Light/dark theme, modern UI | Snipping Tool, Snagit | Comfortable for long sessions | M | yes – cards 02-04 |
| Select / move / delete one mark | Snagit, ShareX, Greenshot | Fix one mistake | M | yes – card 09 |
| Global hotkeys (F9/F10) | All capture tools | Capture without leaving the app under test | M | already in SnapDoc |
| Active-window capture | Snagit, ShareX, Greenshot, Snipping Tool | Clean, focused evidence | S | yes – card 12 |
| Repeat last region | Greenshot, ShareX | Same framing across steps | S | yes – card 13 |
| Copy step image to clipboard | Snipping Tool, ShareX, Greenshot, Snagit | Paste into a bug tracker | S | yes – card 14 |
| Crop / trim a step | Snagit, ShareX, Greenshot, Snipping Tool | Remove noise | S | yes – card 15 |
| Pass/Fail status + expected vs actual per step | None (gap in all tools) | Maps to the test case result | S | yes – card 16-17 |
| Environment info block (OS, screen, app version) | Steps Recorder | Reproducibility and audit | S | yes – card 18 |
| Auto caption from window title | Steps Recorder; Scribe/Tango/Snagit (AI text) | Pre-filled step text | S | yes – card 19 |
| Click-location marker | Steps Recorder, Scribe, Tango | Shows exactly what was clicked | S | yes – card 20 |
| Auto-capture on each click | Steps Recorder, Scribe, Tango, Snagit Step Capture | Hands-free step recording | M | yes – card 21 |
| HTML / Markdown export | Scribe, Tango, Steps Recorder (MHT) | Paste into wiki, Jira, pull request | S | yes – card 22 |
| OCR text extraction | Snipping Tool Text Actions, Snagit Grab Text, ShareX | Searchable, copyable values | M | later |
| Auto-redact personal data (emails, phones, cards) | Snipping Tool Quick redact, Snagit, Tango, Scribe | Safe sharing | M | later (needs OCR) |
| Batch blur same area across steps | Tango | Redact one field everywhere | M | later |
| Magnifier while selecting a region | Greenshot, ShareX, Snagit | Pixel-precise selection | M | later |
| Magnify callout annotation | Snagit, ShareX | Enlarge tiny text | M | later |
| Include mouse cursor in capture | Snagit, ShareX | Shows pointer position | S | later |
| Spotlight / dim outside area | Snagit, ShareX | Focus attention | S | later |
| Image hash (SHA-256) in report | None (gap) | Shows evidence was not altered | S | later (roadmap: Audit info) |
| Auto-save naming pattern | ShareX, Greenshot | Predictable file names | S | later |
| Report templates / layouts | Snagit | Branded, consistent reports | M | partly done (templates, 0.3.0); logo/cover on roadmap |
| After-capture actions | ShareX | Automate copy/save/caption | M | later |
| Colour picker / ruler tool | ShareX, Snipping Tool | Visual UI checks | S | later |
| Scrolling / long-page capture | Snagit, ShareX | Whole page in one image | L | later |
| GIF export | Snipping Tool, ShareX, Snagit | Lightweight repro in tickets | M | later |
| Screen recording (video) | Snipping Tool, Snagit, ShareX | Timing and animation bugs | L | later |
| Cloud upload / share link | ShareX, Scribe, Tango, Snagit | Team sharing | L | no |
| AI-written step descriptions | Scribe, Tango, Snagit | Richer captions | L | later, opt-in only (roadmap) |
| Publish to Notion / Confluence | Scribe, Tango | Wiki publishing | L | no |
| Live blur in browser before capture | Tango | Personal data never captured | L | no |

## Notes from the research

- **Steps Recorder (psr.exe) is deprecated.** Since 2024 Windows shows a deprecation banner, and Microsoft names no click-capture replacement. Auto-capture on click (card 21) fills that gap.
- **Commercial tools are moving to click-to-capture.** Snagit added "Step Capture" in 2025, the same model Scribe and Tango use.
- **Snipping Tool now has OCR "Text actions" with Quick redact.** OCR-based auto-redaction is a good *later* feature, and it would be local, private and free.
- **No tool records pass/fail, expected vs actual, or an evidence hash.** These are SnapDoc's niche and cost little.
- Some details are not fully verified: Greenshot's pixelate tool, and the paid tiers of Scribe and Tango.
  (Greenshot's counter is confirmed: "Add counter (I)" in its source, December 2026.)
- **Look and feel** (toolbars, tool keys, colour pickers, Windows 11 design values) was researched separately
  for the UI revamp: see [UI_SPEC.md](UI_SPEC.md) §2 and its sources table.
