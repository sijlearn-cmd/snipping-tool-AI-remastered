# 106 · The main toolbar can't be lost by a right-click (bug)

role: frontend
depends: —
size: S

**Story:** As a tester, I want the main toolbar to stay on screen whatever I right-click, so that I never lose Capture, Import and Export partway through a test.
**Role:** frontend · **Size:** S · **Depends on:** — · **Roadmap item:** Bugs (owner report, 2026-12-12)

> **Owner decision needed before anyone writes code.** Pick option 1, 2, 3 or 4 below (or a mix, such as 2 + 4).
> The developer session does only the option the owner picked. Delete the options not chosen from this card first.

## The bug, in plain words
Owner's report: *"after right clicking on window and selecting main option the toolbar option at the top is gone"*.
The window then shows the title bar and goes straight to the Test case ID / Tester / Environment strip.

**Why it happens:** `_build_toolbar` in `src/snapdoc/gui/main_window.py` makes the toolbar with `QToolBar("Main")`
and adds it to the window. Qt's main window (`QMainWindow`) has a built-in right-click menu (`createPopupMenu`) that
lists every toolbar as a tick box, using the toolbar's name: here, "Main". Un-ticking "Main" hides the toolbar.
That menu only opens when you right-click a toolbar or the space around it, so once the only toolbar is hidden there is
nothing left to right-click, and no way back until the app is restarted.
(The app does not save toolbar state with `saveState`, so a restart brings the toolbar back today.)

**Why it matters:** Nielsen's usability heuristic 3, "User control and freedom", says every action needs a clearly
marked way to undo it **[Industry standard: Nielsen Norman Group, 10 Usability Heuristics]**. Here the undo is hidden.

## Already on a branch (not merged)
Branch `claude/charming-rubin-2mls47`, commit `7ca6ee7`, does **option 1** below: it overrides `createPopupMenu` to
return `None`, adds `test_no_popup_menu_to_hide_the_toolbar` in `tests/test_gui.py` and the note
`changes/fix-toolbar-hidden.md`. The owner did not ask for it, so it waits for this decision.
If the owner picks option 1, that commit can be reused (rename the note to `changes/106-toolbar-cannot-be-lost.md`).
If not, the branch is dropped and the work starts from `main`.

## Options

| | Option | What the tester sees | Work | Risk |
|---|---|---|---|---|
| 1 | **Remove the right-click menu** | Right-clicking the toolbar does nothing | Done on the branch (5 lines + 1 test) | If a dockable panel is ever added, its show/hide menu is gone too |
| 2 | **Keep the menu, but "Main" can't be hidden** | Same as 1 today: Qt skips an empty menu (from Qt's source; the test confirms it) | About 1 line + 1 test | None found |
| 3 | **Keep the menu, add a way back** | Can hide the toolbar, then bring it back from a shortcut or menu | M-sized: the app has no menu bar, and the toolbar's own "⋯" menu is hidden with it | A new shortcut to learn; a hidden toolbar still confuses testers |
| 4 | **Forget toolbar visibility; always show it at launch** | A restart fixes it | Nothing to build: the app already behaves this way | Doesn't fix the bug: the toolbar is still lost until a restart |

Details:
1. **Remove the menu.** `createPopupMenu()` returns `None`, so Qt shows no menu. Simple and already tested.
2. **Lock the toolbar.** Hide its tick box: `tb.toggleViewAction().setVisible(False)`. This removes exactly the
   dangerous item and nothing else, so a future side panel (dock) could still get its own show/hide tick box.
   It says in code what we mean: "the main toolbar is part of the window, not an optional panel".
3. **Add a way back.** Needs a place that stays visible when the toolbar is hidden, for example a keyboard shortcut
   (Ctrl+Shift+T, "Show toolbar") or a right-click menu on the header strip. Office does this with Ctrl+F1 for the ribbon.
   More code, a new shortcut to document, and testers still meet a missing toolbar first.
4. **Always show it at launch.** We don't save toolbar state, so this is already true. Worth keeping as a rule
   (never add `saveState` for the main toolbar), but on its own it is not a fix.

**Recommendation: option 2** **[Best practice]**. Windows Snipping Tool and most single-toolbar apps don't let you
hide their only command bar at all. Option 2 gets the same result as option 1 for the tester, with the smallest change,
and doesn't block future panels. Option 1 is a fine second choice (it's already written). Options 3 and 4 add work or don't
fix the problem, so they are **our own choice** to skip unless the owner wants a hideable toolbar for screen space.

## Acceptance criteria (for option 2; the developer rewrites them for another option)
- [ ] Given the main window, when Qt builds its right-click menu (`createPopupMenu()`), then there is no visible item that hides the main toolbar (no "Main" tick box).
- [ ] Given the main window is open, then the main toolbar is visible and stays visible after the right-click menu's actions are all triggered.
- [ ] Given the app is closed with the toolbar showing and started again, then the toolbar is visible (unchanged behaviour; no `saveState` added).
- [ ] Error case: given the toolbar's own toggle action is triggered from code (`toggleViewAction().trigger()`), then the window still has a way to show the toolbar again, or the test documents that this path is unreachable for a tester.
- [ ] `docs/USER_GUIDE.md` needs no change (nothing new for the tester to learn); say so in the change note.
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/gui/main_window.py (outline first; `_build_toolbar`, about line 220)
- tests/test_gui.py (outline first; find the main-window fixture)

## Files to change
- src/snapdoc/gui/main_window.py
- tests/test_gui.py
- changes/106-toolbar-cannot-be-lost.md (new)

Option 3 would also need `docs/USER_GUIDE.md` (the new shortcut) and probably `gui/actions.py`; if the owner picks it,
re-size the card to M first.

## Tests to add
- `tests/test_gui.py`: `test_popup_menu_cannot_hide_main_toolbar` (option 2) or keep `test_no_popup_menu_to_hide_the_toolbar` (option 1).
- `tests/test_gui.py`: `test_main_toolbar_visible_on_start`.

## Ready-to-paste prompt
```
Do card 106 (docs/tasks/106-toolbar-cannot-be-lost.md) with option <N>, which the owner picked.
Follow CLAUDE.md and the playbook, and use the developer agent (frontend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
If the option is 1, start from commit 7ca6ee7 on branch claude/charming-rubin-2mls47; otherwise start from main.
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/106-toolbar-cannot-be-lost.md (not CHANGELOG.md, not the board),
and open a PR titled "fix: main toolbar can't be hidden by a right-click (card 106)".
```
