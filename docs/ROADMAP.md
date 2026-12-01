# SnapDoc modernization roadmap

Goal: grow SnapDoc into a modern capture-and-annotate tool for test evidence,
in **small cards that each fit one Claude Code session** and read only a few files.

How to use: pick the lowest-numbered card whose dependencies are done, open it in
`docs/tasks/`, and paste its *Ready-to-paste prompt* into a new session.
Tick the card's boxes when it's merged, and tick it here.

## Phase 0: Foundation (do these first, in order)
| Card | Title | Size | Depends on |
|---|---|---|---|
| [ ] [01](tasks/01-pytest-characterization.md) | pytest + characterization tests for report.py and session.json | S | — |
| [ ] [02](tasks/02-core-session.md) | Session model + session.json I/O into `core/` | M | 01 |
| [ ] [03](tasks/03-split-gui.md) | Split app.py into `gui/` modules (no behaviour change) | M | 02 |
| [ ] [04](tasks/04-core-export-capture.md) | Export + capture into `core/` (shims kept) | S | 02 |

## Phase 1: Modern viewing & UI
| Card | Title | Size | Depends on |
|---|---|---|---|
| [ ] [05](tasks/05-zoom-pan.md) | Zoom & pan in the preview | S | 03 |
| [ ] [06](tasks/06-theme-toolbar.md) | Light/dark theme + icon toolbar | M | 03 |
| [ ] [07](tasks/07-layout-empty-state.md) | Spacing, rounded panels, collapsible settings, empty state | S | 06 |

## Phase 2: Annotation
| Card | Title | Size | Depends on |
|---|---|---|---|
| [ ] [08](tasks/08-annotation-model.md) | Annotation model in `core/`, stored in session.json v2 | M | 02 |
| [ ] [09](tasks/09-annotation-render-export.md) | Pillow renderer; burn-in on export only | M | 04, 08 |
| [ ] [10](tasks/10-colour-picker.md) | Tool bar, colour picker, recent colours, one-click highlight colour | S | 03, 08 |
| [ ] [11](tasks/11-draw-basic-shapes.md) | Draw rectangle, ellipse, arrow, line | M | 05, 09, 10 |
| [ ] [12](tasks/12-highlighter-badge-text.md) | Highlighter, numbered badge, text label | M | 11 |
| [ ] [13](tasks/13-blur-redact.md) | Blur / redact | S | 11 |
| [ ] [14](tasks/14-select-move-delete.md) | Select, move, delete a shape | M | 12, 13 |
| [ ] [15](tasks/15-shape-style-edit.md) | Per-shape colour and stroke width | S | 10, 14 |
| [ ] [16](tasks/16-undo-redo.md) | Undo / redo | M | 14 |

## Phase 3: Recommended features (from FEATURE_IDEAS.md)
| Card | Title | Size | Depends on |
|---|---|---|---|
| [ ] [17](tasks/17-active-window-capture.md) | Active-window capture | S | 04 |
| [ ] [18](tasks/18-repeat-last-region.md) | Repeat last region | S | 03 |
| [ ] [19](tasks/19-copy-to-clipboard.md) | Copy step image to clipboard | S | 09 |
| [ ] [20](tasks/20-crop-step.md) | Non-destructive crop | S | 09, 11 |
| [ ] [21](tasks/21-pass-fail-expected-actual.md) | Pass/Fail + expected vs actual | M | 03, 04 |
| [ ] [22](tasks/22-environment-info.md) | Environment info block | S | 04 |
| [ ] [23](tasks/23-auto-caption-window-title.md) | Auto caption from window title | S | 17 |
| [ ] [24](tasks/24-click-marker.md) | Click-location marker | S | 09 |
| [ ] [25](tasks/25-auto-capture-on-click.md) | Auto-capture on each click (recorder mode) | M | 23, 24 |
| [ ] [26](tasks/26-html-markdown-export.md) | HTML and Markdown export | S | 09 |

## Dependency list (critical paths)
- **Foundation:** 01 → 02 → 03 and 02 → 04. Everything else needs these.
- **UI:** 03 → 05 (zoom); 03 → 06 → 07 (theme, then layout).
- **Annotation:** 02 → 08 → 09 (needs 04) → 11 (needs 05 and 10) → 12, 13 → 14 → 15 (needs 10) and 16.
- **Capture extras:** 04 → 17 → 23; 09 → 24; 23 + 24 → 25 (recorder mode).
- **Independent once their parent is done:** 18 (after 03), 19, 26 (after 09), 20 (after 11), 21 (after 03 + 04), 22 (after 04).

Cards with no dependency between them can run in parallel sessions,
e.g. 05, 06 and 08 can all start right after 03.

## Later / not planned
Features marked *later* or *no* in [FEATURE_IDEAS.md](FEATURE_IDEAS.md), such as OCR,
auto-redaction of personal data, GIF export and scrolling capture, will get cards
when Phase 3 is done. Anything bigger than **M** must be split before work starts.

## Rules for every card
- Logic in `core/` with tests; `gui/` stays thin.
- Original PNGs are never modified; annotations are burned in only on export.
- `session.json` stays backwards compatible (bump `version`, migrate on load).
