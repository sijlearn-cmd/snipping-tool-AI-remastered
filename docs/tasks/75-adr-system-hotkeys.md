# 75 · ADR 0005: system hotkeys on Windows

role: architect
depends: —
size: S

**Story:** As the owner, I want the hotkey approach decided and written down before code changes, so that every hotkey card builds the same thing.
**Role:** architect · **Size:** S · **Depends on:** — · **Roadmap item:** Modern feel: custom hotkeys, post-capture quick bar and mini mode, settings moved into Export, layout fixes (Round 10, G1)

**Why:** [SHAREX_GAP_ANALYSIS.md](../SHAREX_GAP_ANALYSIS.md) §4 G1: pynput's listener does not swallow the key, so the app under test reacts too (F11 full screen, Shift+F10 context menu in the "repeat region" shot, F10 menu bar), and it can't tell when another app already owns a key. The gap analysis proposes Windows' `RegisterHotKey`. That replaces how a core feature works on the owner's platform, so it gets an ADR first (playbook Definition of Ready).

**How (our own choice; the developer may change details, not the criteria):**
Write `docs/adr/0005-system-hotkeys.md` in the layout of ADR 0004 (Status, Date, Decided by, Context, Options, Decision, Consequences). Options to compare at least: (a) keep pynput `GlobalHotKeys`; (b) `RegisterHotKey` through `ctypes` on a small thread with its own message loop, pynput elsewhere; (c) Qt native event filter on the main window's handle (`QAbstractNativeEventFilter`, `WM_HOTKEY`). For each: does the key reach the app under test, can it report "already registered" (`ERROR_HOTKEY_ALREADY_REGISTERED`, 1409), threads, testing without Windows, packaging (no new dependency). Also decide: what happens on macOS/Linux (pynput as today), and whether the recorder's click listener stays on pynput (it should: it needs mouse clicks, not keys). Cite Microsoft's `RegisterHotKey` docs.

## Acceptance criteria
- [ ] Given the ADR, then it lists at least the three options above with pros and cons, and one decision with the reason.
- [ ] Given the decision, then it names the module (`src/snapdoc/hotkey_win.py`), its public functions, how a clash is reported to the GUI, and the fallback on other platforms.
- [ ] Given the ADR, then each claim about Windows behaviour is marked as a standard (with source), confirmed, or likely.
- [ ] Given the owner hasn't seen it, then the PR description starts with "Owner decision needed" only if the ADR changes what the owner asked for (F-keys stay default either way).
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- docs/SHAREX_GAP_ANALYSIS.md (§4 G1 only)
- docs/adr/0004-local-ocr.md (for the layout)
- src/snapdoc/gui/capture_flow.py (`setup_hotkeys`, `stop_hotkeys`)

## Files to change
- docs/adr/0005-system-hotkeys.md (new)

## Tests to add
- None (decision record). Cards 76 and 77 test the decision.

## Ready-to-paste prompt
```
Do card 75 (docs/tasks/75-adr-system-hotkeys.md). Follow CLAUDE.md and the playbook, and use the architect agent.
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/75-adr-system-hotkeys.md (not CHANGELOG.md, not the board),
and open a PR titled "docs: ADR 0005 system hotkeys (card 75)".
```
