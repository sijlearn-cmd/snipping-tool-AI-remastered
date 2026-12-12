# SnapDoc makeover and smart captions: requirements (Round 12)

- Status: proposed. Accepted when the owner merges this file. Written by a BA session, 2026-12-12.
- Input: the owner's ask ("the UI needs a complete makeover; make it user friendly"), four design directions on the
  design canvas (link in the PR; private to the owner), the owner's pick (2026-12-12): **Option A "Focused studio"
  plus Option C's one-click results**, and the owner's new ask: **captions written from what was clicked; the page
  title is no longer used**.
- Output: cards 106-116 on the [board](tasks/README.md#round-12-makeover-and-smart-captions-cards-106-116) and
  [ADR 0006](adr/0006-captions-from-ui-automation.md).

Labels as in [UI_SPEC.md](UI_SPEC.md): **[Standard]** published standard or platform guidance, **[Best practice]**
well-supported advice, **[Our choice]** a SnapDoc decision. **Confirmed** = seen in this session's render or code.

## 1. Today (Confirmed, offscreen render at 1280 x 800)
Pictures: [light](design/round12-evidence/today-main-light.png), [dark](design/round12-evidence/today-main-dark.png)
(generated sample steps, no real data).

| # | Problem | Where |
|---|---|---|
| T1 | Toolbar labels are cut to "R…n", "Full…reen", "Wi…ow", "No …lay", "Exp…ord" | `MAIN_TOOLBAR` has 6 capture items + Import + Export; `actions._LabelFitter` |
| T2 | Six capture buttons for one job ("take a screenshot"); the first action isn't obvious | `MAIN_TOOLBAR` |
| T3 | Step captions in the list stop after two lines with "…"; status is a coloured dot only | `step_list.elide_lines`, `_with_dot` |
| T4 | Marking 20 steps Pass means opening each step | `step_editor._result_bar` |
| T5 | Caption, result and notes sit above and below the screenshot, so the picture gets less height | `step_editor` layout |
| T6 | Captions are the window title ("Checkout – My Shop"), which says where, not what | `step_flow.on_captured`, `recorder.click_caption` |

Rules behind T1-T5: fewer, clearer choices and progressive disclosure **[Best practice: NN/g]**; colour must not be the
only way to show status **[Standard: WCAG 2.2 SC 1.4.1]**; put commands near what they act on (Fitts's law)
**[Best practice]**.

## 2. The chosen design
- **R1 Toolbar:** one **New capture** split button (click = the last mode used; arrow = Region, Window, Full screen,
  Repeat last region, Delay, Screen), **Record clicks (F8)**, **Import**, then on the right Undo and **Export report**
  (split, as today) and More. At 1280 px every label is fully visible. **[Our choice]**
- **R2 Step list:** each row shows the full caption (up to 3 lines) and its own **Pass / Fail / Blocked** buttons
  with text, so a run can be marked without opening steps (Option C's idea). **[Our choice]**
- **R3 Step details panel on the right:** caption, result, expected and actual move out of the screenshot column
  into a right panel; the Test case ID / Tester / Environment fields move into its *Report* section. The screenshot
  gets the full middle column. **[Our choice]**
- **R4 Smart captions:** see §3.

## 3. Smart captions (owner ask, gap G3)
**User story.** As a tester, I want each step's caption to say what I clicked, so that I don't retype
"Click Add to Cart" for every step and the report reads like test steps.

How it works ([ADR 0006](adr/0006-captions-from-ui-automation.md)): at the click (recorder) or at the hotkey
(manual capture), SnapDoc asks Windows UI Automation what is under the pointer or has the focus: its name and
kind. It works offline, with no AI.

| You click | Caption |
|---|---|
| Button "Add to Cart" | Click "Add to Cart" |
| Link "Order history" | Click "Order history" |
| Drop-down "Size" | Open the "Size" drop-down |
| Item "Large" in the "Size" list | Select "Large" from "Size" |
| Item "Save as" in the "File" menu | Choose "Save as" from the "File" menu |
| Tab "Shipping" | Open the "Shipping" tab |
| Check box "I agree to the terms" | Tick "I agree to the terms" (Untick when it was ticked) |
| Option button "Express delivery" | Choose "Express delivery" |
| Text box "Email" | Click in the "Email" box |
| Password box | Click in the password box |
| Anything with no name | Recorder: Click here · hotkey capture: empty caption |

Acceptance (each becomes tests in cards 109-115):
- Given the recorder is on, when the tester clicks a button named "Add to Cart", then the new step's caption is
  *Click "Add to Cart"*, with no window title.
- Given a hotkey capture right after the tester opened the "Size" drop-down, then the caption is
  *Open the "Size" drop-down*.
- Given an element whose name is an email address, then the caption is *Click the link* (or the kind), never the email.
- Given a password box, then nothing typed in it is read or saved.
- Given UI Automation is slow (over 300 ms) or not available (macOS, Linux), then capture still works and the
  caption falls back as in the table.
- Given QSettings `auto_caption` is off, then captions start empty, as today.
- The details panel shows "Written from your click: button 'Add to Cart'" until the tester edits the caption.

**Owner check after card 110 merges:** run `python scripts/uia_probe.py` on the Windows PC, click a button, a
drop-down and a text box in Chrome or Edge and in one desktop app, and paste the output in the PR or a comment.
Cards 113-114 wait for that check if the probe shows empty names.

## 4. Out of scope
- AI-written captions from the screenshot (roadmap Phase 4, opt-in only).
- OCR fallback for controls with no name (ADR 0006 option e): later, if testers need it.
- Options B and D from the canvas; the mark-up toolbar stays as it is.
