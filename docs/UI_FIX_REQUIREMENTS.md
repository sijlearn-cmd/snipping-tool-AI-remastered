# SnapDoc UI fixes: requirements (Round 7)

- Status: proposed. Accepted when the owner says yes or merges this file. Written by the BA agent, 2026-12-06.
- Input: the owner's 4 reported issues with screenshots (2026-12-06), the Round 6 spec [UI_SPEC.md](UI_SPEC.md)
  and mockup [ui-revamp-dark.png](design/ui-revamp-dark.png) / [light](design/ui-revamp-light.png).
- Output: requirements R1-R4 below, then 7 cards (51-57), written to `docs/tasks/` and the [board](tasks/README.md#round-7-ui-fixes-cards-51-57) on 2026-12-07.

**Labels** (same as UI_SPEC.md): **[Standard]** = a published standard (WCAG 2.2) or the platform owner's
official guidance (Microsoft / Qt docs). **[Best practice]** = well-supported advice, not a rule.
**[Our choice]** = a SnapDoc decision another team could make differently.
**Confirmed** = reproduced and measured in this session. **Likely** = read from the code, not yet seen on Windows.

## 0. Summary

| # | Owner's report | Root cause | Status | Severity |
|---|---|---|---|---|
| 1 | The built UI doesn't look like the promised mockup | Theme gives *every* button a border and panel fill, checkboxes have no tick, header icons don't follow the theme, step rows and the settings form were never re-laid out (9 gaps, §1) | Confirmed | Medium: looks unfinished, some contrast failures |
| 2 | Collapsing "Report settings" leaves no way to bring it back | The collapsed strip is 40 px wide but padding eats it all: the "show" button is **0 px wide**. The state is saved, so a restart doesn't help | Confirmed | **High: you lose the settings for good** |
| 3 | The screenshot shows through the colour picker | The pop-over is marked translucent, and its background is never painted: **alpha 0** inside its edge | Confirmed | High: colours and text are hard to read |
| 4 | SnapDoc jumps to another place after a region capture | After every capture the window is re-shown with `showNormal()`, which **un-maximizes / un-snaps** it | Confirmed in code + offscreen; Windows snap case Likely | High: happens on every capture |

**Why did #1 slip through?** Round 6 cards checked code facts (tokens exist, sizes, keys, contrast numbers)
but nobody compared a picture of the *running* window with the mockup. Card 57 adds that check.

## How this was checked (method)

1. Read the owner's screenshots and the repo's mockup PNG side by side.
2. Read only the files behind each issue (list in §6).
3. Rendered the real app offscreen (`QT_QPA_PLATFORM=offscreen`) in dark theme, collapsed the panel, opened the
   colour pop-over, and measured widget sizes and pixels. Scripts: not committed (scratch). Card 57 turns them
   into a proper tool. Renders (1×, Linux offscreen, sample steps with test captions):
   [window today](design/round7-evidence/today-dark-open.png) ·
   [settings collapsed: empty strip, no button](design/round7-evidence/today-dark-settings-collapsed.png) ·
   [colour pop-over: no background](design/round7-evidence/today-dark-colour-popover.png).
4. Web research for standards (sources in §7).

---

## R1. Make the built UI match the mockup

**User story.** As a tester, I want SnapDoc to look like the approved mockup, so that it feels like a finished
Windows 11 app and every control is easy to read in both themes.

### Gap list (rendered app vs `docs/design/ui-revamp-dark.png`)

| Gap | What you see today | Mockup / spec | Root cause (file:line) | Rule |
|---|---|---|---|---|
| G1 | Every toolbar, mark-up, step-header and zoom button is a **boxed** square with a border and grey fill | Flat buttons; a background only on hover/pressed/checked | `theme.py:100` styles `QPushButton, QToolButton` with `background: $panel; border: 1px solid $border` for *all* buttons | Fluent 2 says use subtle/transparent buttons when there are many minor actions; UI_SPEC §6.2 "Hover: hover background, no border change" **[Standard]** |
| G2 | Drop-down buttons ("No delay", ⋯, step ⋯, Export ▾) show Qt's small triangle squeezed into the bottom-right corner | A chevron beside the label; ⋯ has no arrow | No `::menu-indicator` / `::menu-button` rules in `theme.py` | UI_SPEC §4 ("⋯ icon only") **[Our choice]** |
| G3 | Step-list header icons are faint (your screenshot) or invisible (dark theme after switching) | Clear 20 px icons | `step_list.py:105` tints the icons **once, at start-up**; a theme switch never re-tints them | Icons need 3 : 1 contrast, WCAG 2.2 SC 1.4.11 **[Standard]** |
| G4 | Checked boxes ("Show capture time…") are solid blue squares with **no tick** | Blue box with a white ✓ | `theme.py:116-118` sets a fill for `:checked` but no check-mark image | The check is "information needed to identify state", WCAG SC 1.4.11 **[Standard]**; Fluent checkbox shows a ✓ **[Standard]** |
| G5 | Step rows are 106 px tall with 160 × 96 thumbnails; long captions wrap to 4 lines and cause a **horizontal scroll bar** | ~66 px rows, ~96 × 54 px thumbnails, captions cut at 2 lines with "…" | `step_list.py:26` (`THUMB`), `:83` (word wrap), `:186` (row size) | Show more steps at once; NN/g minimalist design [B4] **[Best practice]** |
| G6 | Settings is one long two-column form; the hide button sits alone in a big empty row; the Logo row has ~180 px of empty space | Header row "Report settings" + chevron; three cards (**Report**, **Layout**, **Watermark**); labels above fields | `settings_panel.py:66-121` (one `QFormLayout`, chevron in its own row) | Labels above fields are faster to scan and fit a narrow panel **[Best practice]** (see §7: UW, CDC, W3C G162) |
| G7 | Thick bars between the three panes and between tool groups | 1 px divider lines | `theme.py:114` (`QSplitter::handle` fill, default width); `markup_bar.py:58` (`QFrame.VLine` default look) | Fluent dividers are 1 px `neutralStroke2` **[Standard]** |
| G8 | Image info line sits under the zoom row | Info left, zoom right, on one row | `step_editor.py` layout | Mockup **[Our choice]** |
| G9 | Placeholders cut off ("Expected result (op…") | Short placeholders "Expected result" / "Actual result" | `step_editor.py` placeholder text | Mockup **[Our choice]** |

Not a gap: the colour chip is missing while **Select** is active. That's what the spec asks for (UI_SPEC §8).

### Acceptance criteria (Given / When / Then)

- Given either theme, when the window opens, then toolbar, mark-up, step-header and zoom buttons have **no border and a transparent background at rest**; hover shows `hover`, pressed shows `pressed`, checked shows `accent_subtle` (G1).
- Given text fields, combo boxes and check boxes, when the window opens, then they **keep** their visible border (`border_strong`), so you can still see where to type (G1).
- Given a button with a menu (Capture options, Export ▾, ⋯), when it's drawn, then the arrow is a chevron **beside** the label, and the ⋯ buttons show **no arrow** (G2).
- Given the app started in light theme, when the user switches to dark (or back), then every step-header icon is re-tinted and has ≥ 3 : 1 contrast with its background (G3).
- Given a checked check box in either theme, when drawn, then it shows a ✓ mark with ≥ 3 : 1 contrast against the box fill (G4).
- Given a step with a 120-character caption, when listed, then the row shows at most 2 lines ending in "…", the full caption is the tooltip, and the list has **no horizontal scroll bar** (G5).
- Given a 1280 × 800 window, when 10 steps are listed, then at least 7 rows are fully visible (G5; today about 6 at 820 px).
- Given the settings panel open, when drawn, then the title "Report settings" and the hide chevron share **one row**, and fields sit in three titled cards: **Report** (Title, Test case ID, Tester, Environment, Description), **Layout** (Header, Footer, Template, Cover page, Table of contents, Screenshots per page, Logo, Capture time, Page numbers, OS info), **Watermark** (Show watermark, text) (G6).
- Given no logo chosen, when the panel is drawn, then the Logo row is no taller than one button row (G6).
- Given a window shorter than the settings, when the panel is open, then the panel **scrolls**; nothing is cut off (G6).
- Given both themes, when drawn, then pane dividers and tool-group separators are 1 px `divider` lines, and each pane divider still has a drag area of at least 4 px (G7).
- Error case: given a theme switch while a menu or pop-over is open, when it closes, then nothing keeps the old theme's colours.

Out of scope: new features, Mica/acrylic window backgrounds, bundling Fluent icon files (UI_SPEC §9).

---

## R2. The settings panel can always be brought back

**User story.** As a tester, I want to hide the report settings to get more room for the screenshot, **and always
be able to get them back with one click**, so that I never lose access to the report title, tester and watermark.

**Root cause (Confirmed).**
- `settings_panel.py:36` sets the collapsed strip to `STRIP_WIDTH = 40` px. The group box adds 12 px padding each
  side, plus border and layout margins, so the reopen chevron gets **0 px of width**. Measured: chevron
  `QRect(x=22, y=380, w=0, h=27)`. It is "visible" to Qt but nobody can see or click it.
- The splitter (`main_window.py:280-283`) also lets you **drag the panel to 0 px**. Measured: sizes `[299, 1293, 0]`.
  Qt splitters allow this by default (`childrenCollapsible` is true) [Q4].
- The collapsed state is saved (`ui/settings_collapsed`, `settings_panel.py:35, 64`), so **restarting doesn't fix it**.
  The only way back today is editing the registry.

**Rules this breaks.** User control and freedom: always offer a clearly marked way back (NN/g heuristic 3) [B7]
**[Best practice]**. Target size ≥ 24 × 24 px, WCAG SC 2.5.8 [W4] **[Standard]**. Windows' own NavigationView keeps a
visible pane-toggle button, and in "Minimal" mode that button is the only thing shown [M6] **[Standard]**
(platform pattern). VS Code also puts a panel toggle button in its title bar [S8] **[Best practice]**.
**One button, no keyboard shortcut**: the owner chose a visible button over a shortcut (2026-12-06) **[Our choice]**.

**Acceptance criteria**
- Given the panel is open, when it is drawn, then **one collapse/expand button** sits at the right end of the "Report settings" header row: icon ›, tooltip and accessible name "Hide report settings", 32 × 32 px (never under 24 × 24, WCAG SC 2.5.8 [W4]).
- Given the panel is open, when the user clicks that button, then the panel shrinks to a strip, the preview gets the space, and the **same button stays fully visible at the top of the strip**: icon ‹, tooltip and accessible name "Show report settings", 32 × 32 px.
- Given the panel is collapsed, when the user clicks the button, then the panel opens at its previous width.
- Given either state, when the user hovers the button, then it shows the `hover` background, so it reads as clickable.
- Given the panel is collapsed, when the user opens **⋯ More**, then a checkable item "Report settings" is there and toggles the panel (a backup route; owner confirmed 2026-12-07).
- No keyboard shortcut is added for this toggle.
- Given the panel is collapsed and SnapDoc restarts, when the window opens, then the strip **and its button** are visible.
- Given the user drags the pane divider to the far right, when they let go, then the panel **stops at its minimum width** or snaps to the collapsed strip. It never reaches 0 px. The same applies to the step list on the left.
- Given keyboard only, when the user tabs to the strip button and presses Space or Enter, then the panel opens (WCAG SC 2.1.1 [W7] **[Standard]**).
- Error case: given saved settings that say "collapsed" from an older version, when the app starts, then the button is still visible (no state can hide the panel with no way back).

Chevron direction: keep today's (open panel shows ›, collapsed strip shows ‹, pointing where the panel will move).
The mockup draws ‹ on the open panel; we don't copy that. **[Our choice]**

---

## R3. The colour picker has a solid background

**User story.** As a tester marking up a busy screenshot, I want the colour picker to sit on a solid panel, so
that I can see the swatches, the "Recent" row, "Custom colour…" and the hex field clearly.

**Root cause (Confirmed).** `colour_popover.py:83` sets `Qt.WA_TranslucentBackground` (to allow round corners),
and the style sheet rule `#ColourPopover { background: … }` (`:150`) is not painted on that translucent window.
Measured: the pixel just inside the top edge is `rgba(0, 0, 0, 0)` (fully transparent), and the
"Custom colour…" text and the border are invisible in the offscreen render, just like your screenshot. So it
fails on Linux too, not only Windows; Qt's tracker also has reports of translucent frameless windows misbehaving on Windows [Q5]. It is the only `Qt.Popup` in `gui/`;
the width menu is a normal `QMenu` and is fine.

**Rules this breaks.** Text contrast ≥ 4.5 : 1, WCAG SC 1.4.3 [W1], and 3 : 1 for the swatches' ring,
SC 1.4.11 [W2]. Over a random screenshot neither can be guaranteed **[Standard]**. Windows flyouts are an
elevated layer with a 1 px stroke [M7]. Their material, Acrylic, is so heavily blurred and tinted that content
behind is unreadable, and Qt style sheets can't draw Acrylic (UI_SPEC §6.6), so the solid colour is our version
of it **[Standard]** for the layer, **[Our choice]** for solid.

**Acceptance criteria**
- Given either theme, when the pop-over opens over any screenshot, then every pixel inside its border is the `panel` colour (opaque, alpha 255), with a 1 px `border` edge and 8 px (`radius_overlay`) corners. Square corners are acceptable if round ones would need translucency.
- Given the pop-over is open, when drawn, then "Colour", "Recent", "Custom colour…" and the hex text meet 4.5 : 1 against `panel` in both themes.
- Given the user switches theme, when the pop-over next opens, then it uses the new theme's colours.
- Unchanged behaviour (regression checks): 2 clicks to any colour, Esc closes without change, a click outside closes it, arrow keys move between swatches, Enter picks.
- Error case: given an invalid hex code, when Enter is pressed, then the field shows the `danger` border (as today) and the pop-over stays opaque.

---

## R4. SnapDoc stays where it was after a capture

**User story.** As a tester capturing 10-50 steps, I want SnapDoc to come back to the **same place, size and
state** after each capture, so that I don't have to move or re-snap it every time.

**Root cause (Confirmed in code and offscreen).** `capture_flow.py:116` hides the window before the grab
(correct: it must not appear in the screenshot). `_finish()` (`:162-168`) then calls **`showNormal()`**. On
Windows that is `SW_SHOWNORMAL`, which "restores" a maximized window to its normal size and position [M8].
Measured offscreen: maximized **before** = True, **after** = False. Your side-by-side layout is a snapped
window (Win + ← / →). GTK hit the same bug with snapped windows and fixed it by using `SW_SHOW` (show at the current
size and position) instead of `SW_SHOWNORMAL` [X1] **[Best practice]** (another toolkit's precedent). This
affects **all** capture modes (region, full screen, window, repeat) and cancelled region captures, because they
all go through `_finish()`.

**Rules this breaks.** Users expect a window to stay where they put it; Qt's own guidance for putting a window
back is to save and restore geometry **and** state (normal / maximized / full screen) together [Q6] **[Standard]**
(tooling docs). Consistency and user control, NN/g heuristics 3-4 [B4][B7] **[Best practice]**.

**Acceptance criteria**
- Given SnapDoc is in a normal window at a set position and size, when the user does a region capture, then afterwards it has the **same position, size and monitor**.
- Given SnapDoc is **maximized**, when any capture finishes, then it is still maximized.
- Given SnapDoc is **snapped** to half the screen on Windows, when any capture finishes, then it is still snapped in the same place (owner's manual check on Windows; offscreen can't simulate snap).
- Given the user cancels a region capture (Esc), when the overlay closes, then the same rules hold.
- Given SnapDoc was **minimized** and the capture came from a global hotkey, when it finishes, then it stays minimized and beeps (unchanged).
- Given a capture error (message box), when it is dismissed, then the window is back in its original place.
- Error case: given the monitor SnapDoc was on is unplugged during the capture, when it comes back, then it appears fully on a connected screen (Qt's `restoreGeometry` does this check [Q6]).

Not changed: SnapDoc still hides itself during a capture, so it never appears in your screenshots.

---

## 5. Proposed cards (Round 7: UI fixes)

Each is one session and one PR (playbook `task-cards.md`). File lists are the "Files to change".

| Card | Title | Req. | Size | Depends | Files to change |
|---|---|---|---|---|---|
| 51 | Settings panel: one always-visible collapse/expand button, More-menu item, no 0 px collapse | R2 | S | — | `gui/settings_panel.py`, `gui/main_window.py`, `tests/test_settings_panel.py`, `tests/test_gui.py` |
| 52 | Colour pop-over: solid background in both themes | R3 | S | — | `gui/colour_popover.py`, `tests/test_colour_bar.py` |
| 53 | Window keeps its place, size and state after a capture | R4 | S | — | `gui/capture_flow.py`, `tests/test_capture_flow.py` (new) ¹ |
| 54 | Theme: flat buttons, menu chevrons, checkbox tick, 1 px dividers | R1 G1 G2 G4 G7 | M | — | `gui/theme.py`, `gui/markup_bar.py`, `tests/test_theme.py` |
| 55 | Step list and editor: compact rows, 2-line captions, icons follow the theme | R1 G3 G5 G8 G9 | M | — | `gui/step_list.py`, `gui/step_editor.py`, `tests/test_step_list.py`, `tests/test_step_editor.py` (new) |
| 56 | Settings panel: three boxes, labels above fields | R1 G6 | M | 51 | `gui/settings_panel.py`, `tests/test_settings_panel.py` |
| 57 | UI render script: light/dark PNGs of the real window for every UI PR | process | S | — | `scripts/render_ui.py`, `tests/test_render_ui.py`, `docs/DEVELOPER_GUIDE.md` |

¹ No test covers `CaptureFlow` today (grep of `tests/`), so 53 starts its own test file and shares nothing with 51.
G8 and G9 (`step_editor.py`) are small, so they ride in card 55 **[Our choice]**.

**Order and parallel waves.** Bugs first (they block daily use), then looks, with 57 early so cards 54-56 can
attach before/after pictures.
- Wave 1: **51, 52, 53, 57** together (no shared files).
- Wave 2: **54, 55, 56** together (56 needs 51 merged first; all three attach pictures from 57).

**Definition of Done extra for UI cards (54-56):** the PR includes before/after PNGs from `scripts/render_ui.py`
in both themes, and the owner compares them with the mockup before merging. **[Our choice]**

**Open questions for the owner**
- Q1. ~~Shortcut to toggle the settings panel?~~ **Answered 2026-12-06:** no shortcut; a collapse/expand button (R2).
- Q2. ~~Settings grouping?~~ **Answered 2026-12-07:** 3 boxes as in the mockup (Report / Layout / Watermark), as written in R1/G6.
- Q3. ~~⋯ More menu item as well as the button?~~ **Answered 2026-12-07:** yes, keep it as a backup (R2).

---

## 6. Files read to write this (traceability)

Nothing outside the internet was used except these repo files, the playbook, and your two screenshots.

| File | Part read | Used for |
|---|---|---|
| `CLAUDE.md` | all (loaded automatically) | Session rules, file map, design rules |
| Playbook `playbook/SKILL.md`, `references/grooming.md`, `references/task-cards.md` (repo `sijlearn-cmd/ai-project-playbook`) | all | Story format, Given/When/Then, card size, Definition of Ready/Done, parallel waves |
| `.claude/agents/ba.md` | all | BA role: check code and open PRs first, no app code edits |
| `docs/tasks/README.md` | all | Card numbering (next = 51), what Round 6 promised, rules for every card |
| `docs/UI_SPEC.md` | all | The promised design, labels, sources S1-S7, W1-W7, M1-M5, F1-F4 |
| `docs/design/ui-revamp-dark.png` | image | The mockup to compare against |
| `src/snapdoc/gui/settings_panel.py` | lines 1-135 | Issue 2 root cause, G6 |
| `src/snapdoc/gui/main_window.py` | outline, lines 119-147, 255-348 | Splitter setup, how to build the window in a script |
| `src/snapdoc/gui/colour_popover.py` | all | Issue 3 root cause |
| `src/snapdoc/gui/capture_flow.py` | all | Issue 4 root cause |
| `src/snapdoc/gui/theme.py` | grep of QSS rules only | G1, G2, G4, G7 |
| `src/snapdoc/gui/step_list.py` | lines 20-119 + grep | G3, G5 |
| `src/snapdoc/gui/markup_bar.py`, `colour_bar.py` | grep only | G7 separators; how to open the pop-over |
| `ROADMAP.md`, `docs/FEATURE_IDEAS.md` | grep only | No existing item for these fixes |
| `tests/` | file list only | Test file names for the cards |
| GitHub open PRs | `gh api …/pulls` | None open, so no card repeats work |

## 7. Sources (web)

IDs W1-W7, M1-M5, F1-F4, B1-B6, S1-S7 and Q1-Q3 are the ones already in [UI_SPEC.md §10](UI_SPEC.md#10-sources).
New for this document:

| Id | Source | Label | Used for |
|---|---|---|---|
| W8 | [WCAG 2.2 Understanding SC 1.4.11 Non-text Contrast](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast) | Standard | The ✓ in a check box is state information, needs 3 : 1 |
| M6 | [Microsoft Learn: NavigationView](https://learn.microsoft.com/windows/apps/design/controls/navigationview) · [IsPaneToggleButtonVisible](https://learn.microsoft.com/en-us/windows/windows-app-sdk/api/winrt/microsoft.ui.xaml.controls.navigationview.ispanetogglebuttonvisible) | Standard (platform) | A visible toggle for a collapsible pane |
| M7 | [Microsoft Learn: Layering and elevation in Windows 11](https://learn.microsoft.com/en-au/windows/apps/design/signature-experiences/layering) · [Materials](https://learn.microsoft.com/en-gb/windows/apps/design/signature-experiences/materials) | Standard (platform) | Flyouts are an elevated layer with a 1 px stroke, Acrylic material |
| M8 | [Microsoft Learn: ShowWindow (SW_SHOWNORMAL vs SW_SHOW)](https://learn.microsoft.com/da-dk/windows/win32/api/winuser/nf-winuser-showwindow) | Standard (platform) | Why `showNormal()` moves a maximized window |
| F5 | [Fluent 2: Button usage](https://fluent2.microsoft.design/components/web/react/button/usage) · [Fluent UI React button appearances](https://cdn.jsdelivr.net/npm/@fluentui/react-button@9.3.75/dist/index.d.ts) | Standard (platform) | Subtle/transparent buttons for many minor actions |
| Q4 | [Qt 6: QSplitter (childrenCollapsible, setCollapsible)](https://doc.qt.io/qt-6/qsplitter.html) | Tooling | Panes can be dragged to 0 px by default |
| Q5 | [QTBUG-134257](https://bugreports.qt.io/browse/QTBUG-134257) · [QTBUG-106962](https://bugreports.qt.io/browse/QTBUG-106962) | Tooling (bug reports; seen in search results, not read in full) | Background only: our own measurement is the evidence |
| Q6 | [Qt 6: Restoring a Window's Geometry](https://doc.qt.io/qt-6/restoring-geometry.html) | Tooling | Save/restore geometry **and** maximized state; off-screen check |
| B7 | [NN/g: User Control and Freedom](https://www.nngroup.com/articles/user-control-and-freedom/) | Best practice | Always a clearly marked way back |
| S8 | [VS Code: Custom layout](https://code.visualstudio.com/docs/configure/custom-layout) | Market | A visible button that shows and hides a side panel |
| X1 | [GTK/GNOME bug 698652](https://bugzilla.gnome.org/show_bug.cgi?id=698652) | Best practice (precedent) | `SW_SHOWNORMAL` un-snaps windows; fixed with `SW_SHOW` |
| L1 | [University of Washington: Forms](https://depts.washington.edu/ux/user-interface/forms) · [CDC: Labels on the top](https://www.cdc.gov/wcms/4.0/cdc-wp/special-purpose/old-forms/labels-top.html) · [W3C technique G162](https://www.w3.org/WAI/WCAG22/Techniques/general/G162) | Best practice | Labels above fields |

Not verified, so not used for any rule: whether ShareX/Snagit restore a snapped window after capture (no
reliable source found), and NN/g's own wording on label position (their page wasn't in the results).
