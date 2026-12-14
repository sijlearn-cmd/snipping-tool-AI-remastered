# SnapDoc GUI spec: UI revamp (Round 6)

- Status: proposed (accepted when the owner merges the grooming PR). Decisions: [ADR 0003](adr/0003-ui-design-system.md).
- Date: 2026-12-04 · Written by: the BA agent, from market research (sources at the end).
- Build plan: cards 40-50 on the [board](tasks/README.md#round-6-ui-revamp-cards-40-50). Picture: [mockup](design/ui-revamp-mockup.html)
  ([light](design/ui-revamp-light.png), [dark](design/ui-revamp-dark.png)).

**How to read the labels.** Each rule says where it comes from, as CLAUDE.md asks:
- **[Standard]**: an industry standard. Either a published standard (W3C WCAG 2.2), or the platform
  owner's official design guidance (Microsoft's Windows 11 / Fluent 2 guidance; the owner runs SnapDoc on Windows).
- **[Best practice]**: common, well-supported advice (Nielsen Norman Group, what leading tools do). Not a rule.
- **[Our choice]**: a decision for SnapDoc. Another team could choose differently.

## 1. Goal

SnapDoc's features now match or beat the market (pass/fail per step, redaction, five export formats),
but the window still looks like a developer tool: one row of 24 buttons, text-only mark-up buttons and
a long strip of tiny colour squares. Testers compare it with Snagit and the Windows Snipping Tool.
The revamp makes SnapDoc **look and feel like a modern Windows 11 app** without changing what it does.

**Who for:** a tester capturing 10-50 steps per run, mostly with hotkeys, on a 1280-1920 px wide screen.

**How we'll know it worked** (each is checked by a test in the cards):
1. The main toolbar fits in a 1024 px wide window with nothing pushed into Qt's hidden "»" menu (today: 24 items, ~1,900 px).
2. Every text and icon colour pair meets WCAG AA contrast in both themes (today: 4 failures, §3).
3. Every clickable control is at least 24 × 24 px (today: colour swatches are 20 × 20 px).
4. Every mark-up tool has a one-key shortcut (today: none).
5. Picking any palette colour takes at most 2 clicks, and every swatch says its colour's name.

## 2. Market scan: what leading tools do

| Pattern | Snagit (TechSmith) | Windows Snipping Tool | Greenshot | Figma | SnapDoc today |
|---|---|---|---|---|---|
| Main bar | Customisable editor toolbar; tools, effects and share targets [S1] | Small bar: **New**, a snip **mode** drop-down (rectangle, window, full screen, freeform), a **delay** drop-down [S3] | One toolbar, file actions at the top | Floating tool bar | 24 buttons in one row, text under each icon |
| Tool keys | Ctrl+1…9 for the first toolbar positions [S2] | Ctrl+E toggles Quick markup [S4] | **One letter per tool**: R box, E ellipse, L line, A arrow, T text, H highlight, O obfuscate, C crop, I counter, Esc select [S5] | V move, R rectangle, O ellipse, L line, Shift+L arrow, T text [S6] | None |
| Tool options | A **Tool Properties** panel shows only the selected tool's settings; **Quick Styles** save favourites [S1] | Pen and highlighter each keep their own colour and thickness [S4] | Colour and line-width buttons in the tool strip; keys 0-9 pick colours [S5] | Right-hand properties panel | Every option always visible in a second row |
| Colour | Preset colours, **eyedropper**, hex/RGB entry [S7] | Colour swatches per pen [S4] | Colour dialog with recent colours | Swatches + hex + eyedropper | 8 swatches + 8 recent + 4 highlight swatches + "More…", all 20 px squares, hex codes as tooltips |
| Export | One **Share** button with destinations [S1] | Save / copy / share | File menu + toolbar | Export panel | Five separate export buttons |

**Takeaways.**
- *Grouped, short command bars win.* Every competitor shows far fewer top-level commands than SnapDoc and
  hides rare ones (delay, screen choice, theme) one click away. **[Best practice]** (progressive disclosure, NN/g [B3]).
- *Tools are icons with a letter key.* Greenshot's letters are the de facto convention for Windows capture
  editors; Figma's V for "select" is the convention in design tools. **[Best practice]**
- *Options follow the tool.* Snagit shows only the selected tool's properties, so a tester never wonders which
  colour row applies. **[Best practice]**
- *Eyedropper and hex entry are expected* in a paid-grade colour picker. Qt's own colour dialog already has
  both ("Pick Screen Color" and an HTML field) [Q3], so we get them for free. **[Our choice]**

## 3. What's wrong today (audit, measured)

| # | Problem | Evidence | Rule broken |
|---|---|---|---|
| A1 | 24 toolbar items; at 1280 px wide the right end (Export, New, Open, Theme) falls into Qt's "»" menu | `MAIN_TOOLBAR` in `gui/main_window.py` | Fewer choices = faster decisions (Hick's law) and progressive disclosure [B3] **[Best practice]** |
| A2 | 5 buttons reuse another button's icon (Repeat and Auto-fit = Region; Record = Full Screen; Duplicate = New; Replace = Import) | `icon=` values in `MAIN_TOOLBAR` | Consistency: one picture, one meaning (NN/g heuristic 4 [B4]) **[Best practice]** |
| A3 | Step commands (Up, Down, Delete, Duplicate, Replace) sit in the top bar, far from the step list they act on | layout | Fitts's law: put commands near what they act on [B2] **[Best practice]** |
| A4 | Mark-up tools are 10 text buttons with no icons and no keys; "Select" is 8th of 10 | `gui/step_editor.py` | Recognition, efficiency of use [B4] **[Best practice]** |
| A5 | Colour bar: up to 21 swatches of 20 × 20 px with 3 px gaps; two palettes side by side, so the tester must know which applies to which tool | `gui/colour_bar.py` | Target size minimum 24 × 24 px, WCAG 2.2 SC 2.5.8 (AA) [W4] **[Standard]** |
| A6 | Selected swatch ring is `#222` on a dark panel: **1.15 : 1** | measured | Non-text contrast ≥ 3 : 1, WCAG SC 1.4.11 (AA) [W2] **[Standard]** |
| A7 | Dark theme: white text on a checked button (`#5b9cff`) is **2.75 : 1** | measured | Text contrast ≥ 4.5 : 1, WCAG SC 1.4.3 (AA) [W1] **[Standard]** |
| A8 | Hint and info text use inline `#888` / `#777`: **3.28 : 1** (light) and **3.08 : 1** (dark) | `step_list.py`, `step_editor.py` | WCAG SC 1.4.3 (AA) [W1] **[Standard]** |
| A9 | Dark theme: the preview canvas stays light grey (`#eef0f3`), a 14 : 1 glare patch in a dark window | `gui/preview.py` | Theme consistency **[Our choice]** |
| A10 | Only 6 colour tokens: no hover, pressed, disabled, focus, success/danger colours; no type scale, spacing or radius tokens | `gui/theme.py` | Design tokens: Fluent 2 defines all of these [F1] **[Standard]** for Windows apps |
| A11 | Swatch tooltips say `#e53935`, not "Red" | `colour_bar.py` | Don't rely on colour alone, WCAG SC 1.4.1 (A) [W5] **[Standard]** |

Contrast numbers come from the WCAG 2.x formula run on the exact hex values. Card 40 turns this check into
a test (`colours.contrast_ratio`), so a future colour change can't quietly break it.

## 4. Spec A: command bar (main toolbar)

> Round 12 changed this bar (one New capture button, Record clicks). The current bar is in §11.

```
┌───────────────────────────────────────────────────────────────────────────────────────────────┐
│ [▭ Region] [🖥 Full screen] [▢ Window] [↻ Repeat] [● Record] [⏱ No delay ▾] │ [⤓ Import]     … spacer …     [⇪ Export Word │▾] [⋯] │
└───────────────────────────────────────────────────────────────────────────────────────────────┘
  Capture group                                                           Add group                  Export (accent)       More
```

| Group | Item | Shows | Shortcut | Notes |
|---|---|---|---|---|
| Capture | Region | icon + label | F10 | |
| | Full screen | icon + label | F9 | |
| | Window | icon + label | F11 | Windows only, as today |
| | Repeat | icon + label | Shift+F10 | Disabled until a region was captured, as today |
| | Record | icon + label, checkable | F8 | When on: red dot icon, label "Recording", `danger_subtle` background |
| | Capture options | icon + current delay ("No delay" / "Delay 3 s") + ▾ | — | Drop-down with **Delay** (0-10 s) and **Screen** (All screens / Screen 1…). Replaces the always-visible spin box and combo box |
| Add | Import | icon + label | — | |
| *(spacer)* | | | | Pushes the next items to the right edge |
| Export | Export ▾ | **split button**, accent fill: "Export Word" + ▾ | — | Click opens the **Export dialog** (format, report options, page picture), then the save dialog. The format is preselected from the **last used format** (first run: Word). ▾ = menu: Word, PDF, HTML, Markdown, JSON, each with its icon, and each opens the same dialog. A successful export makes its format the new default (QSettings `export/last_format`) |
| More | ⋯ | icon only, tooltip "More" | — | Menu, in order: New session, Open session…, Mini mode, ─, Theme ▸ (Light / Dark / System, radio items), Report settings… (opens the Export dialog without exporting), Show quick card after capture (checkable), Shortcuts… |

Removed from the bar: **Up, Down, Delete, Duplicate, Replace, Auto-fit** (move to the step list, below),
**Watermark** and the rest of the report options (they moved to the Export dialog; the old side panel is gone),
**Theme** (into More). Shortcuts stay the same everywhere; the default keys are in the USER_GUIDE.

**Rules**
- Text sits **beside** the icon, not under it (Windows 11 command-bar style), which halves the bar's height. Bar height 40 px, buttons 32 px high, icons 20 × 20 px. **[Standard]** (Windows command bar: 20 px icons in the bar, 16 px in menus [M3])
- Icons always have a visible label in the main bar; only ⋯ is icon-only. **[Best practice]** (NN/g: icons need text labels [B1])
- Groups are separated by a 1 px `divider` line with 8 px either side; buttons inside a group are 4 px apart. **[Standard]** (Fluent 4 px spacing grid [F2])
- Commands are ordered by frequency, most used on the left; rare ones go into ⋯. **[Standard]** (Windows command bar: primary vs secondary/overflow commands [M3]; Apple HIG: group by function and frequency [A1])
- Exactly **one** accent-filled button in the window: Export. **[Best practice]** (Fluent: one primary action per view [F3])
- Tooltips give the name, what it does and the shortcut: "Region: capture part of the screen (F10)". **[Our choice]**

### Step list header (built)

```
Steps · 12                         [⧉] [⇄] [↑] [↓] [🗑] [⋯]
┌───────────────────────────────┐   Duplicate, Replace image…, Move up, Move down, Delete, More ▸ Auto-fit all…
│ [thumb] 1. Click Add to Cart  │
```
- Title "Steps · 12" in **body strong**; the old "(drag to reorder)" hint becomes the list's empty-area
  placeholder and the header tooltip. **[Our choice]**
- Icon-only 28 × 28 px buttons (standard glyphs, each with a tooltip and the same items in the right-click menu,
  so every command also has a text label one click away). **[Best practice]** (Fitts's law: next to the list [B2])
- The right-click menu gains Duplicate, Replace image…, Move up, Move down (today: Copy image, Copy caption, Delete).
- Each row shows the step's result two ways: a coloured dot and a 3 px coloured bar on the left edge
  (green Pass, red Fail, amber Blocked), with screen-reader text that names the result. Rows with no result have neither. (`gui/step_list.py`, card 84)

### Window layout (as built)
> Round 12 replaced the toolbar and moved the step fields into a right-hand panel. The current layout is in §11.

The side panel is gone. The window is one toolbar, a **header strip**, then a split view. Report options
live in the **Export dialog**.

```
┌ toolbar: [Region] [Full screen] [Window] [Repeat] [Record] [No delay ▾] │ [Import]   …   [Export Word ▾] [⋯] ┐
├ header strip: Test case ID [      ]   Tester [      ]   Environment [      ]                                   ┤
├ Steps · N (left, 300 px) │ first-run tips (until "Got it")                                                    │
│  thumbnails             │ mark-up row: tools · colour · width · undo redo · ⋯                              │
│                         │ step header: "Step 2 of 5", caption box, ✓ Pass  ✕ Fail  – Blocked               │
│                         │ preview (the screenshot)                                                          │
└ status bar: messages, and the file-size notice when an export is over 20 MB ─────────────────────────────────┘
```

- **Header strip** (`gui/report_header.py`): one thin row above the split, with Test case ID, Tester and
  Environment as labelled fields. It is a `ReportForm` showing only its `"header"` rows.
- **Step list** is on the left, starts at 300 px and cannot be dragged to 0 px. The editor takes the rest.
- **Editor** (`gui/step_editor.py`), top to bottom: first-run tips (a strip of three one-line tips with a
  **Got it** button, hidden for good after the click), the mark-up row, the step header, the preview.
- **Export dialog** (`gui/export_dialog.py`): a format list on the left, the report options (a `ReportForm`
  showing its `"report"` rows) in the middle, and a page sketch on the right. OK exports, Cancel changes nothing.
  For Markdown and JSON, which keep the original screenshots, the page, watermark and image-quality controls grey out.
- **Narrow windows:** when the labels do not fit, the toolbar switches to icons (tooltips still name each
  button). The Export button keeps its label longest. (`gui/main_window.py`, card 85)
- **Other surfaces:** the **quick card** after each capture (`gui/quick_card.py`), **mini mode**, a slim
  always-on-top bar with Region, Window, Full, Record, a Steps count, Export and ⤢ (`gui/mini_bar.py`), and the
  **Shortcuts** dialog (`gui/shortcuts_dialog.py`).

### Step card header (built)
`gui/step_header.py`, shown above the preview.

- **Heading:** "Step N of M" in the `subtitle` role, on the left. No text when no step is selected.
- **Result chips:** **✓ Pass**, **✕ Fail**, **– Blocked** on the right, pill-shaped, at least 26 px high.
  Clicking a lit chip clears the result; otherwise only one chip is lit. **Ctrl+Shift+P** sets Pass and
  **Ctrl+Shift+F** sets Fail; Blocked has no key. A lit chip is filled with its colour (`success`, `danger`,
  `warning`) and its text uses `on_accent`. The label carries the meaning, not only the colour.
- **Caption box:** one line for short text. It grows to three lines and then scrolls. Enter finishes editing;
  pasted text loses its line breaks so a caption stays one paragraph. (card 83)

## 5. Spec B: icon style

All icons stay **drawn in code with QPainter and tinted from the theme** (no image files, see ADR 0003).
They follow the Fluent System Icons "regular" (outline) style. **[Standard]** for the style; **[Our choice]** to draw our own.

| Rule | Value | Source |
|---|---|---|
| Design grid | 20 × 20 px (drawn on the existing 64 × 64 canvas, 3.2 × scale) | Fluent icons come in fixed sizes 16/20/24 px; command bars use 20 px [F4][M3] **[Standard]** |
| Live area | 16 × 16 px centred (2 px padding) → 6.4 px padding on the 64 canvas | Fluent spacing ramp's 2 px value exists "to account for padding in the Fluent icons" [F2] **[Standard]** |
| Stroke | 1.5 px at 20 px → **5 px** pen on the 64 canvas (today 4) | Segoe Fluent Icons use a 1 epx single stroke [M4]; 1.5 px at 20-24 px is common in Fluent-style sets **[Best practice]** |
| Caps and joins | Round | as today **[Our choice]** |
| Colour | `text` token normally; `accent` when the button is checked; `text_disabled` when disabled | **[Our choice]** |
| One meaning per icon | No icon reused for a different command (test enforces it) | NN/g consistency [B4] **[Best practice]** |

New glyphs (cards 41 and 45): `repeat` (region corners + circular arrow), `record` (filled dot in a ring),
`duplicate` (two stacked pages), `replace` (picture + two swap arrows), `auto-fit` (four arrows pointing in),
`capture-options` (stopwatch), `export` (arrow leaving a tray), `more` (three dots), `select` (pointer arrow),
`box`, `ellipse`, `line`, `arrow`, `highlight` (marker tip), `badge` (circle with "1"), `text` ("T"),
`redact` (eye with a slash), `crop` (crop marks), `undo`, `redo`, `clear-marks` (eraser), `reset-crop`.

## 6. Spec C: theme (`gui/theme.py`)

The theme becomes a small **design-token** set: named values for colour, corner radius, spacing and text
size, all mapped to Microsoft's Fluent 2 tokens (read from the official `@fluentui/tokens` package [F1]).
Widgets ask for a token by name; nothing outside `theme.py` writes a hex colour (a test enforces this, card 49).

### 6.1 Colours

Existing names (`window`, `panel`, `text`, `muted`, `accent`, `border`) keep their meaning, so other code keeps working.
Contrast is against the background it's used on (WCAG formula; AA needs 4.5 : 1 for text, 3 : 1 for icons and borders).

| Token | Use | Light | Dark | Fluent 2 source [F1] | Contrast (L / D) |
|---|---|---|---|---|---|
| `window` | App background, toolbars | `#f5f5f5` | `#1f1f1f` | neutralBackground3 / neutralBackground2 | — |
| `panel` | Lists, inputs, cards, menus | `#ffffff` | `#292929` | neutralBackground1 | — |
| `canvas` | Behind the screenshot in the preview | `#ebebeb` | `#141414` | neutralBackground5 / neutralBackground3 | — |
| `hover` | Button hover | `#ebebeb` | `#383838` | subtleBackgroundSelected / subtleBackgroundHover | text 13.0 / 11.7 |
| `pressed` | Button pressed | `#e0e0e0` | `#2e2e2e` | subtleBackgroundPressed | — |
| `text` | Main text, icons | `#242424` | `#ffffff` | neutralForeground1 | 15.5 / 14.6 on panel |
| `muted` | Secondary text, captions | `#616161` | `#adadad` | neutralForeground3 | 6.2 / 6.5 on panel |
| `text_disabled` | Disabled text/icons | `#bdbdbd` | `#5c5c5c` | neutralForegroundDisabled | exempt (WCAG 1.4.3) |
| `border` | Control outlines | `#d1d1d1` | `#666666` | neutralStroke1 | decorative |
| `divider` | Group separators, panel edges | `#e0e0e0` | `#525252` | neutralStroke2 | decorative |
| `border_strong` | Input fields, check boxes (must be seen) | `#616161` | `#adadad` | neutralStrokeAccessible | 6.2 / 6.5 ✓ (≥ 3) |
| `accent` | Links, checked tool icon, focus edge of inputs, selection outlines | `#0f6cbd` | `#479ef5` | brandForeground1 | 5.4 / 5.2 on panel |
| `accent_fill` | Export button background | `#0f6cbd` | `#115ea3` | brandBackground | white text 5.4 / 6.7 |
| `accent_fill_hover` | | `#115ea3` | `#0f6cbd` | brandBackgroundHover | |
| `accent_fill_pressed` | | `#0c3b5e` | `#0c3b5e` | brandBackgroundPressed | |
| `accent_subtle` | Checked tool / toggle background | `#ebf3fc` | `#082338` | brandBackground2 | accent on it 4.8 / 5.7 |
| `on_accent` | Text on `accent_fill` | `#ffffff` | `#ffffff` | neutralForegroundOnBrand | |
| `focus` | Keyboard focus ring (2 px) | `#000000` | `#ffffff` | strokeFocus2 | 19.3 / 16.5 on window |
| `success` | Pass | `#0e700e` | `#54b054` | green shade10 / tint30 | 6.3 / 5.3 |
| `danger` | Fail, Recording, warnings | `#bc2f32` | `#e37d80` | red shade10 / tint30 | 5.9 / 5.2 |
| `warning` | Blocked | `#c43501` | `#e9835e` | darkOrange shade10 / tint30 | 5.4 / 5.5 |
| `danger_subtle` | Record button while recording | `#fdf6f6` | `#3f1011` | red tint60 / shade40 | danger on it 5.5 / 5.8 |

The brand blue moves from `#2f6fdb` to Fluent's `#0f6cbd`, the Windows 11 default accent family, so SnapDoc
looks native next to Snipping Tool. **[Standard]** for the values, **[Our choice]** to adopt them.
Following the Windows accent colour the user picked is a later idea (Qt 6.6+ exposes it), not this round.

**"Navy and sky" theme** (card 96, **[Our choice]**; light base, brand colours from the owner's colour research,
[OWNER_FEEDBACK_2026-12-10.md](OWNER_FEEDBACK_2026-12-10.md) §2). Only the tokens below differ from Light; every other token is the same.
The bright logo blue `#0099D8` gives white text only 3.2 : 1, so accents use the darker logo blue.

| Token | Navy and sky | Contrast |
|---|---|---|
| `window` | `#F7F9FB` | `text` 14.7 |
| `border` | `#B9C3CD` | decorative |
| `muted` | `#5C5D60` | 6.6 on panel |
| `accent`, `accent_fill` | `#0076BC` | white text 4.9; `accent` on panel 4.9 |
| `accent_fill_hover` | `#00629D` | white text 6.5 |
| `accent_fill_pressed` | `#003057` | white text 13.5 |
| `accent_subtle` | `#E6F4FB` | `accent` on it 4.3 |
| `focus` | `#003057` | 13.5 on panel |

### 6.2 States

| State | Look | Source |
|---|---|---|
| Hover | `hover` background, no border change | Fluent subtle button **[Standard]** |
| Pressed | `pressed` background | **[Standard]** |
| Checked (toggle, active tool) | `accent_subtle` background, icon and text in `accent` | **[Standard]** (Fluent toggle) |
| Disabled | `text_disabled` for text and icon, no hover | **[Standard]** |
| Keyboard focus | 2 px `focus` ring; inputs show a 2 px `accent` bottom edge | Focus visible, WCAG SC 2.4.7 (AA) [W6] **[Standard]**; Fluent input style |
| Focus from mouse | Toolbar and tool buttons use `Qt.TabFocus`, so a mouse click never leaves a ring | **[Our choice]** (Qt style sheets have no `:focus-visible`) |
| Pass / Fail / Blocked checked | Label "✓ Pass", "✕ Fail", "– Blocked"; when checked, the chip is filled with `success` / `danger` / `warning` and its text uses `on_accent` (not the accent fill). Built this way in `gui/step_header.py`; the first draft used a border on `panel` instead | Glyph + colour, never colour alone: WCAG SC 1.4.1 [W5] **[Standard]**; colours **[Our choice]** |

### 6.3 Corner radius

| Token | px | Used on | Source |
|---|---|---|---|
| `radius_control` | 4 | Buttons, inputs, combo boxes, tooltips, thumbnails | Windows 11 `ControlCornerRadius` [M1] **[Standard]** |
| `radius_overlay` | 8 | Menus, the colour pop-over, group boxes (cards), the preview frame | Windows 11 `OverlayCornerRadius` [M1] **[Standard]** |
| `radius_round` | 50 % | Colour swatches, the colour chip | **[Our choice]** (round swatches read as "paint", not as buttons) |

### 6.4 Spacing (4 px grid)

| Token | px | Used for | Source |
|---|---|---|---|
| `space_xs` | 4 | Gap between buttons in a group; icon-to-label gap | Fluent spacing ramp, 4 px base [F2] **[Standard]** |
| `space_s` | 8 | Gap between groups; padding inside buttons (left/right) | **[Standard]** |
| `space_m` | 12 | Panel padding (as today), gap between form rows | **[Standard]** |
| `space_l` | 16 | Outer window margins, space above section titles | **[Standard]** |
| `space_xl` | 24 | Empty-state spacing | **[Standard]** |

Sizes: toolbar 40 px high; main-bar and tool buttons 32 × 32 px minimum; step-list header buttons 28 × 28 px;
swatches 24 × 24 px. All ≥ 24 px. **[Standard]** (WCAG SC 2.5.8 AA [W4])

### 6.5 Type scale

| Role | Size / line | Weight | Used for | Source |
|---|---|---|---|---|
| `caption` | 12 / 16 px | Regular | Status bar, step info line, swatch section titles, zoom % | Windows 11 type ramp [M2], Fluent caption1 [F1] **[Standard]** |
| `body` | 14 / 20 px | Regular | Everything by default (the app font) | Windows 11 type ramp, Fluent body1 **[Standard]** |
| `body_strong` | 14 / 20 px | Semibold (600) | Group box titles, "Steps · 12", the Export label | Windows 11 type ramp, Fluent body1Strong **[Standard]** |
| `subtitle` | 20 / 28 px | Semibold (600) | Empty-state heading | Windows 11 type ramp (Subtitle 20/28) **[Standard]** |

Font: **Segoe UI Variable** on Windows 11, falling back to **Segoe UI** (Windows 10), then the system font on
macOS/Linux, set with `QFont.setFamilies` [Q2]. **[Standard]** (Windows 11 system font [M2]).
Roles are applied with a widget property, e.g. `theme.set_role(label, "caption")`, and one QSS rule per role
(`QLabel[role="caption"] { font-size: 12px; color: $muted; }`), using Qt's property selectors [Q1]. **[Our choice]**

### 6.6 What Qt style sheets can't do (so we don't spec it)
No drop shadows or blur (`box-shadow` is not a QSS property) and no CSS transitions. The design gets its depth
from the `window` / `panel` / `canvas` layers and 1 px borders instead, which is how Fluent describes layering
without shadows. **[Our choice]** [Q1]

### 6.7 Mica backdrop (built, card 89)
On Windows 11 (build 22621 or newer) the main window asks Windows for the **Mica** backdrop through the
documented DWM call `DwmSetWindowAttribute` with the system-backdrop type for the main window (`gui/backdrop.py`).
The stylesheet then makes only the window and the toolbar transparent, so the Mica shows through. The step list
and the editor keep their panel colour, so text contrast does not change. **[Standard]** (Microsoft's Mica
guidance for Windows 11, the owner's platform).
On Windows 10, macOS and Linux nothing changes: the call is skipped and the window keeps the plain colours.
Following the Windows accent colour is still not built (see §9).

## 7. Spec D: mark-up tools

One row above the preview (replaces today's two rows). Icon-only 32 × 32 px buttons, grouped:

```
[↖ Select V] │ [▭ R] [◯ E] [╱ L] [↗ A] │ [▬ H] [① N] [T T] │ [⊘ O] [🛡 ▾] [⌗ C] │ (● colour ▾) (═ width ▾) … [↶] [↷] [⋯]
  select         shapes                    emphasis + labels      redact, find sensitive data (Ctrl+Shift+D, a command), crop     style (follows the tool)   undo redo  More: Clear marks, Reset crop
```

| Tool | Key | Source of the key |
|---|---|---|
| Select | **V** | Figma "V" [S6] **[Best practice]** |
| *(no tool: drag pans)* | **Esc** puts the active tool down (with Select and a mark selected, the first Esc only deselects the mark, as today) | Greenshot's Esc leaves the drawing tool [S5] **[Best practice]**; panning with no tool is today's behaviour |
| Box | **R** | Greenshot, Figma **[Best practice]** |
| Ellipse | **E** | Greenshot (Figma uses O, taken by Redact here) **[Best practice]** |
| Line | **L** | Greenshot, Figma **[Best practice]** |
| Arrow | **A** | Greenshot **[Best practice]** |
| Highlight | **H** | Greenshot **[Best practice]**; free-form pen, Shift = straight line (card 101) |
| Badge (numbered) | **N** | **[Our choice]**: "N for number" (Greenshot uses I) |
| Text | **T** | Greenshot, Figma **[Best practice]** |
| Redact | **O** | Greenshot "Obfuscate (O)" **[Best practice]** |
| Crop | **C** | Greenshot **[Best practice]** |

**Rules**
- Letter keys work **only while focus is inside the editor panel and not in a text field** (caption, notes,
  the text-label pop-up). Typing "Arrow" in a caption must never switch tools. This also meets WCAG SC 2.1.4
  Character Key Shortcuts (A), which allows single-key shortcuts that are "active only on focus" [W3]. **[Standard]**
- Tooltip shows name and key: "Box (R): drag to draw a box". **[Our choice]**
- Order and grouping as above: select first, then shapes, then emphasis and labels, then destructive/redacting
  tools last, so the commonest tools are nearest the left edge. **[Best practice]** (Fitts [B2], grouping [A1])
- With no tool active, a left-drag pans the zoomed preview (unchanged). Pressing a tool's key twice, or Esc,
  puts the tool down again. **[Our choice]** (keeps today's pan gesture; Figma instead always has a tool [S6])
- Undo / Redo get icons (`undo`, `redo`) instead of "↶ ↷" text. "Clear marks" and "Reset crop" move into ⋯,
  because both are rare and Clear is destructive. **[Best practice]** (progressive disclosure [B3])

## 8. Spec E: colour and width picker

```
(● ▾)  ← colour chip: a 20 px circle in the current colour, inside a 32 px button
┌──────────────────────────────┐
│ Colour                        │   caption
│ ● ● ● ● ●                     │   palette for the active tool, 24 px circles, 8 px apart
│ ● ● ●                         │
│ Recent                        │   caption, hidden when empty
│ ● ● ● ● ● ● ● ●               │
│ Custom colour…   #e53935      │   opens Qt's colour dialog (has an eyedropper); hex field accepts #rrggbb
└──────────────────────────────┘
(═ ▾)  ← width: Thin 2 px · Medium 4 px (default) · Thick 6 px · Extra thick 10 px · Custom… (1-20 px)
```

**Rules**
- **Options follow the tool** [S1]: Box, Ellipse, Line, Arrow, Badge and Text show the **line palette**; Highlight shows
  the **highlight palette**; the width control appears for Box, Ellipse, Line, Arrow and Highlight (pen widths are the line widths ×4.5: Medium = 18 px); Select (no mark
  selected), Redact and Crop show neither. With a mark selected, the chip shows that mark's colour and a pick
  restyles it (today's behaviour, card 10). **[Best practice]**
- **Two clicks** to any palette or recent colour: chip, then swatch. The pop-over closes on pick; Esc closes it
  without change. **[Our choice]**
- Swatches are **24 px circles** with 8 px gaps. **[Standard]** (WCAG SC 2.5.8 [W4])
- The selected swatch gets a **2 px ring in `text` colour with a 2 px `panel`-coloured gap**, so it shows on
  white, black and every hue, in both themes (ring contrast ≥ 14 : 1). **[Standard]** (WCAG SC 1.4.11 [W2])
- Every swatch has a **name** as tooltip and accessible name ("Red", "Highlight yellow"); custom colours show
  their hex code. **[Standard]** (WCAG SC 1.4.1 [W5])
- Keyboard: Tab into the grid, arrow keys move between swatches, Enter/Space picks. **[Standard]** (WCAG SC 2.1.1 [W7])
- Recent colours: up to 8, newest first, kept in QSettings `marks/recent_colours` (unchanged). **[Our choice]**
- Width presets as a menu with a line drawn at each thickness (like Windows Paint's size menu). **[Our choice]**

**Palette: keep it.** We checked whether a colour-blind-safe set (Okabe-Ito [B5]) would help, using the
Machado 2009 colour-vision simulation [B6]. The closest pair under deuteranopia (the commonest type) only
moves from ΔE 15 (red/green) to ΔE 17 (orange/yellow): not worth changing colours testers know. Names in
tooltips, the ring and the per-tool palette help colour-blind testers far more. **[Our choice]**, backed by measurement.

| Line palette | Name | | Highlight palette | Name |
|---|---|---|---|---|
| `#e53935` | Red (default) | | `#ffeb3b` | Highlight yellow (default) |
| `#fb8c00` | Orange | | `#76ff03` | Highlight green |
| `#fdd835` | Yellow | | `#ff4081` | Highlight pink |
| `#43a047` | Green | | `#40c4ff` | Highlight blue |
| `#1e88e5` | Blue | | | |
| `#8e24aa` | Purple | | | |
| `#000000` | Black | | | |
| `#ffffff` | White | | | |

## 9. Not in this round (and why)

| Idea | Why not now |
|---|---|
| Bundle the official Fluent System Icons (MIT) as SVG files | Adds data files to the Windows build (PyInstaller `collect_data_files`) and a licence notice; drawn icons already tint with the theme. Revisit if the drawn icons look weak in the owner's test. See ADR 0003. |
| A vertical tool rail left of the preview (Greenshot style) | Screenshots are wide (16:9); a rail takes width, which the preview needs more than height. |
| Customisable toolbar (Snagit) | Worth it only after testers ask; adds a settings screen. Roadmap idea. |
| Quick styles / saved favourites (Snagit) | Recent colours cover most of it. Roadmap idea. |
| Follow the Windows accent colour | Needs Qt 6.6+ APIs and Windows-only code paths. Roadmap idea. (The Mica backdrop was added in card 89; see §6.7.) |
| Ribbon (Office style) | Too heavy for ~10 commands. Microsoft's Win32 guidance says toolbars suit a small set of frequently used commands; ribbons pay off for document-authoring programs that need room to grow [M5]. |

## 10. Sources

| Id | Source | Label | Used for |
|---|---|---|---|
| W1 | [WCAG 2.2, SC 1.4.3 Contrast (Minimum)](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) | Standard | 4.5 : 1 text contrast |
| W2 | [WCAG 2.2, SC 1.4.11 Non-text Contrast](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html) | Standard | 3 : 1 for icons, borders, swatch ring |
| W3 | [WCAG 2.2, SC 2.1.4 Character Key Shortcuts](https://www.w3.org/WAI/WCAG22/Understanding/character-key-shortcuts.html) | Standard | Letter keys only while the editor has focus |
| W4 | [WCAG 2.2, SC 2.5.8 Target Size (Minimum)](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html) · [What's new in 2.2](https://www.w3.org/WAI/standards-guidelines/wcag/new-in-22/) | Standard | 24 × 24 px targets |
| W5 | [WCAG 2.2, SC 1.4.1 Use of Color](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html) | Standard | Colour names on swatches |
| W6 | [WCAG 2.2, SC 2.4.7 Focus Visible](https://www.w3.org/WAI/WCAG22/Understanding/focus-visible.html) | Standard | Focus ring |
| W7 | [WCAG 2.2, SC 2.1.1 Keyboard](https://www.w3.org/WAI/WCAG22/Understanding/keyboard.html) | Standard | Keyboard use of the swatch grid |
| M1 | [Microsoft Learn: Geometry in Windows 11](https://learn.microsoft.com/en-us/windows/apps/design/signature-experiences/geometry) · [Corner radius](https://learn.microsoft.com/en-us/windows/apps/design/style/rounded-corner) | Standard (platform) | 4 px controls, 8 px overlays |
| M2 | [Microsoft Learn: Typography in Windows 11](https://learn.microsoft.com/en-us/windows/apps/design/signature-experiences/typography) | Standard (platform) | Type ramp, Segoe UI Variable |
| M3 | [Microsoft Learn: Command bar](https://learn.microsoft.com/en-us/windows/apps/design/controls/command-bar) | Standard (platform) | Primary vs overflow commands, 20 px icons |
| M4 | [Microsoft Learn: Iconography in Windows 11](https://learn.microsoft.com/en-us/windows/apps/design/signature-experiences/iconography) | Standard (platform) | Outline icon style, 1 epx stroke |
| M5 | [Microsoft Learn: Toolbars](https://learn.microsoft.com/en-us/windows/win32/uxguide/cmd-toolbars) · [Ribbons](https://learn.microsoft.com/en-us/windows/win32/uxguide/cmd-ribbons) (Win32 UX guide) | Standard (platform) | Toolbar vs ribbon |
| F1 | [`@fluentui/tokens` on npm](https://www.npmjs.com/package/@fluentui/tokens) (v1.0.0-alpha.25, read 2026-12-04) | Standard (platform) | Every colour, font size and radius value in §6 |
| F2 | [Fluent 2: Layout](https://fluent2.microsoft.design/layout) | Standard (platform) | 4 px spacing grid, 2 px icon padding |
| F3 | [Fluent 2: Button](https://fluent2.microsoft.design/components/web/react/button/usage) | Best practice | One primary (accent) button per view |
| F4 | [Fluent 2: Iconography](https://fluent2.microsoft.design/iconography) · [Fluent UI System Icons (MIT)](https://github.com/microsoft/fluentui-system-icons) | Standard (platform) | Fixed icon sizes, regular/filled styles |
| A1 | [Apple HIG: Toolbars](https://developer.apple.com/design/human-interface-guidelines/toolbars) | Standard (macOS platform) | Group items by function and frequency |
| B1 | [NN/g: Icon Usability](https://www.nngroup.com/articles/icon-usability/) | Best practice | Visible labels next to icons |
| B2 | [NN/g: Fitts's Law](https://www.nngroup.com/articles/fitts-law/) | Best practice | Big targets, close to where they act |
| B3 | [NN/g: Progressive Disclosure](https://www.nngroup.com/articles/progressive-disclosure/) | Best practice | Rare commands one click away |
| B4 | [NN/g: 10 Usability Heuristics](https://www.nngroup.com/articles/ten-usability-heuristics/) | Best practice | Consistency, recognition, minimalist design |
| B5 | [Wong, "Points of view: Color blindness", Nature Methods 2011](https://www.nature.com/articles/nmeth.1618) (Okabe-Ito palette) | Best practice | Colour-blind-safe palette check |
| B6 | [Machado, Oliveira, Fernandes 2009: CVD simulation](https://www.inf.ufrgs.br/~oliveira/pubs_files/CVD_Simulation/CVD_Simulation.html) | Best practice | Simulating colour-blind vision for the check |
| S1 | [Snagit: Explore the Editor](https://www.techsmith.com/learn/tutorials/snagit/how-to-edit-a-screenshot/) · [Customize Snagit](https://www.techsmith.com/learn/tutorials/snagit/customize-snagit) · [Quick Styles](https://www.techsmith.com/learn/tutorials/snagit/quick-styles-and-favorites/) | Market | Toolbar, Tool Properties, Quick Styles, Share |
| S2 | [Snagit Hotkeys Guide](https://www.techsmith.com/learn/tutorials/snagit/snagit-hotkeys/) | Market | Ctrl+1…9 tool shortcuts |
| S3 | [Microsoft Support: Use Snipping Tool](https://support.microsoft.com/en-us/windows/use-snipping-tool-to-capture-screenshots-00246869-1843-655f-f220-97299b865f6b) | Market | Mode and delay drop-downs |
| S4 | [Windows Insider blog, 17 Sep 2025: Snipping Tool Quick markup](https://blogs.windows.com/windows-insider/2025/09/17/paint-snipping-tool-and-notepad-app-updates-begin-rolling-out-to-windows-insiders/) | Market | Pen/highlighter colour and thickness, Ctrl+E |
| S5 | [Greenshot editor strings (source, release/1.3)](https://github.com/greenshot/greenshot/blob/release/1.3/src/Greenshot/Languages/language-en-US.xml) · [Greenshot help](https://getgreenshot.org/help/) | Market | One letter per tool |
| S6 | [Figma: Access design tools from the toolbar](https://help.figma.com/hc/en-us/articles/360041064174) | Market | V/R/O/L/T keys, Move tool active by default |
| S7 | [TechSmith: Match a colour in Snagit with the Color Picker](https://support.techsmith.com/hc/en-us/articles/360029426851-Match-a-Color-in-Snagit-with-the-Color-Picker-Video) | Market | Eyedropper, hex/RGB entry |
| Q1 | [Qt 6: Style Sheets reference](https://doc.qt.io/qt-6/stylesheet-reference.html) · [selector types](https://doc.qt.io/qt-6/stylesheet-syntax.html#selector-types) | Tooling | What QSS supports; property selectors |
| Q2 | [Qt 6: QFont::setFamilies](https://doc.qt.io/qt-6/qfont.html#setFamilies) | Tooling | Font fallback list |
| Q3 | [Qt 6: QColorDialog](https://doc.qt.io/qt-6/qcolordialog.html) | Tooling | Built-in screen colour picker and HTML field |

Not verified, so not used for any rule: ShareX's single-letter editor keys (only a third-party list was
reachable) and whether Snagit keeps a recent-colours list.

## 11. Round 12 (as built)

Round 12 is cards 106 (one New capture button), 107 (Pass / Fail / Blocked buttons on each row), 108 (the step
details panel) and 109 to 115 (smart captions from the clicked control). Sections 4 and "Window layout" above
describe the bar before this round. This section describes what the code does now. **[Our choice]** for the notes.

### Toolbar order (built)

| Order | Control | Notes |
|---|---|---|
| 1 | **New capture** ▾ (split button) | The face repeats the last mode used (Region the first time). The arrow menu lists Region, Window (Windows), Full screen, Repeat last region, the delay (0-10 s) and the screen. Keys: F10, F11, F9, Shift+F10 |
| 2 | **Record clicks** | Checkable. Reads "Recording" and turns red while on. F8 starts or stops it |
| 3 | **Import** | |
| 4 | **Export report** ▾ | Accent button on the right. Its tooltip and menu show the last format used |
| 5 | **⋯** | On the right edge. Menu: New session, Open session…, Mini mode, Theme ▸, Report settings…, Show quick card after capture, Captions from clicks, Shortcuts… |

Source: `gui/main_window.py` (`MAIN_TOOLBAR`, the "more" menu items).

### Three panels (built)

The window is one toolbar, then three panels side by side: **steps list** (left) | **preview** (middle, takes the
spare room) | **step details** (right, `gui/step_details.py`). The old header strip above the split is gone; the
three report fields (Test case ID, Tester, Environment) sit in the **Report** section of the details panel.

The details panel shows, top to bottom: the heading "Step N of M", the **Caption** box, the line
"Written from your click — …" (only while the caption is still the one SnapDoc wrote), the **Result** chips
(✓ Pass, ✕ Fail, – Blocked), **Expected result**, **Actual result**, then **Report** with **Edit report details…**.

- Width: 320 px by default, at least 260 px, saved in QSettings `layout/details_width`. A saved width above half
  the window is ignored.

### Step rows (built, card 107)

Each row in the steps list has **✓ Pass**, **✕ Fail** and **–** (Blocked) buttons. Clicking the lit one again
clears it. With the list focused, the keys P, F, B and 0 (clear) do the same (`gui/step_list.py`,
`RESULT_BUTTONS`, `STATUS_KEYS`).

### Renders

The renders are in `design/round12-evidence/after/` (relative to this file).

![Main window, light theme](design/round12-evidence/after/main-light.png)
![Main window, dark theme](design/round12-evidence/after/main-dark.png)
![Colour pop-over, light theme](design/round12-evidence/after/colour-popover-light.png)
![Colour pop-over, dark theme](design/round12-evidence/after/colour-popover-dark.png)

### Known issues (seen in the 1280 x 800 render)

These are notes only. No fix is part of Round 12.

1. The labels **Record clicks** and **Export report** are cut short at 1280 px width (they show as "Reco…icks"
   and "Exp…ort"). Seen in `main-light.png`.
2. In the step details panel, the **Result** label overlaps the third line of the caption box when the caption
   wraps to three lines. Seen in `main-light.png` (step 2).
