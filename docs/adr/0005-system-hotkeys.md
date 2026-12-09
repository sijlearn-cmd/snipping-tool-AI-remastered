# 0005. System hotkeys on Windows (RegisterHotKey)

- Status: proposed            (later "accepted" or "superseded by NNNN")
- Date: 2026-12-09
- Decided by: architect agent (card 75; gap G1 in `docs/SHAREX_GAP_ANALYSIS.md`), owner accepts by merging

How to read the labels: **[Standard: source]** = written in an official document; **Confirmed** = seen in
SnapDoc's code (where); **Likely** = widely observed, not stated by an official source. Nothing below was run
on Windows: this ADR was written in a Linux container, so every Windows claim is either cited or "Likely".

## Context
SnapDoc's capture hotkeys (F9 full screen, F10 region, Shift+F10 repeat region, F11 window) are global: they
work while SnapDoc is minimised. Today `CaptureFlow.setup_hotkeys` starts pynput's `keyboard.GlobalHotKeys`
on a daemon thread; a `_HotkeyBridge` QObject signal hands each press to the GUI thread; if pynput fails,
in-window `QShortcut`s take over (**Confirmed**, `gui/capture_flow.py` lines 68-102). The recorder's F8
toggle uses a second pynput `GlobalHotKeys`, and its click source reports mouse clicks from another thread
(**Confirmed**, `gui/recorder_flow.py` lines 1-4, 58-60, 88).

Two problems (gap G1):
1. pynput only *listens*: the key also reaches the app under test (**Likely**, not yet seen on Windows). F11
   makes a browser full screen, F10 opens the menu bar, and Shift+F10 opens the context menu
   **[Standard: Microsoft's Windows keyboard shortcuts]**, which then lands in the "repeat region" shot.
2. SnapDoc can't tell when another app already owns a key, so a clash fails silently.

The owner's answer (gap analysis §8, question 2): **keep F-keys as the default**, with presets and a
conflict check. Cards 76-77 build custom keys and a Shortcuts page on top of this decision.

## Options
Sources: [RegisterHotKey](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-registerhotkey),
[UnregisterHotKey](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-unregisterhotkey),
[WM_HOTKEY](https://learn.microsoft.com/en-us/windows/win32/inputdev/wm-hotkey),
[System Error Codes 1300-1699](https://learn.microsoft.com/en-us/windows/win32/debug/system-error-codes--1300-1699-).

**(a) Keep pynput `GlobalHotKeys` (today).**
- Good: works on Windows, macOS and Linux with one code path; already packaged and tested; no new code.
- Bad: the key still reaches the app under test (**Likely**). pynput can block keys on Windows only through
  `win32_event_filter` + `suppress_event()` or `suppress=True` (which blocks *every* key) (**Likely**, pynput docs,
  "Platform specific options"); hand-made blocking inside a hook is fragile. It can't say "already registered":
  a listener never claims a key, so it never clashes. Threads: pynput's own thread, we hop with a signal.
  Testing without Windows: easy (fake the listener). Packaging: no change.
- Privacy: on Windows pynput uses a low-level keyboard hook (`SetWindowsHookEx`, `WH_KEYBOARD_LL`) that sees
  **every** key the tester types, including passwords (**Likely**, pynput's Windows backend).

**(b) `RegisterHotKey` through `ctypes` on a small dedicated thread with its own message loop; pynput elsewhere.**
- How: a daemon thread calls `RegisterHotKey(NULL, id, modifiers | MOD_NOREPEAT, vk)` for each key, then loops
  on `GetMessageW`. With `hWnd` NULL, `WM_HOTKEY` is posted to the calling thread's message queue
  **[Standard: RegisterHotKey, hWnd parameter]**. To stop, another thread sends `PostThreadMessageW(tid, WM_QUIT)`;
  the loop ends and the *same* thread calls `UnregisterHotKey` for each id, because a hotkey belongs to the
  thread that registered it **[Standard: RegisterHotKey / UnregisterHotKey remarks]**.
- Good: the system owns the key, so it is **not** delivered to the app under test (**Likely**: widely
  observed; Microsoft's docs don't say it outright). A clash is reported: `RegisterHotKey` fails if the
  keystrokes are already registered by another hotkey **[Standard: RegisterHotKey, Remarks]**, and
  `GetLastError` gives `ERROR_HOTKEY_ALREADY_REGISTERED` = 1409 **[Standard: System Error Codes]** (read with
  `ctypes.WinDLL("user32", use_last_error=True)` + `ctypes.get_last_error()` **[Standard: Python ctypes docs]**).
  `MOD_NOREPEAT` (0x4000) stops auto-repeat from firing the hotkey again while the key is held
  **[Standard: RegisterHotKey, fsModifiers]**, so holding F9 can't start five captures. Independent of Qt and
  of the main window, so mini mode or a re-created window can't lose the keys. Sees only registered combos.
- Bad: Windows-only code (~150 lines) that we own; one more thread. F12 can't be offered: it is reserved for
  the debugger **[Standard: RegisterHotKey, Remarks]**. Testing without Windows: parsing is pure Python; the
  ctypes calls need a fake `user32` (see Decision 5). Packaging: `ctypes` is in the standard library,
  **no new dependency**, no `snapdoc.spec` change.

**(c) Qt `QAbstractNativeEventFilter` on the main window's HWND, catching `WM_HOTKEY`.**
- Good: same key-swallowing and 1409 clash report as (b) (same API); callback already on the GUI thread, no bridge.
- Bad: tied to the main window's native handle. `RegisterHotKey` can't use a window created by another
  thread **[Standard: RegisterHotKey, Remarks]**, and if Qt re-creates the native window (window-flag changes
  such as stay-on-top or a future mini mode) the hotkeys silently go with the old handle (**Likely**). Puts
  Windows message code inside `gui/`, mixing jobs. Testing without Windows: needs Qt plus a fake native
  event, harder than (b). Packaging: no new dependency.

## Decision
**Option (b).** Reason: it is the only option that both keeps the key away from the app under test and
reports clashes, without tying hotkeys to a Qt window handle; it adds no dependency. Using the OS's
own hotkey API is a **best practice** (ShareX and Snipping Tool-style tools do the same; Microsoft documents
it as the API for system-wide hotkeys).

1. **Module:** `src/snapdoc/hotkey_win.py`. No Qt (design rule). It is safe to import on any platform: it
   loads `user32` only inside `register()` on Windows. Public interface (names may be tuned by card 76):
   - `@dataclass(frozen=True) class Hotkey: modifiers: int; vk: int` (MOD_ALT 1, MOD_CONTROL 2, MOD_SHIFT 4,
     MOD_WIN 8 **[Standard: RegisterHotKey]**).
   - `parse(text: str) -> Hotkey`: `"shift+f10"` → `Hotkey(MOD_SHIFT, 0x79)`; case-insensitive; raises
     `ValueError` for unknown keys and for F12. `label(hk: Hotkey) -> str`: `"Shift+F10"` (for messages).
   - `available() -> bool`: `sys.platform == "win32"` and `user32` loads.
   - `register(bindings: dict[str, str], on_hotkey: Callable[[str], None], *, user32=None) -> Registration`:
     `bindings` maps action → key text (`{"full": "f9", "region": "f10", "repeat": "shift+f10", "window": "f11"}`).
     It starts the thread, waits (short timeout) until every key was tried, then returns.
   - `Registration.failed: dict[str, str]` (action → key text that clashed); `Registration.stop()` posts
     `WM_QUIT`, the thread unregisters and ends; safe to call twice.
2. **Threads:** `on_hotkey(action)` runs on the hotkey thread, so `capture_flow` keeps the `_HotkeyBridge`
   signal hop to the GUI thread (as today).
3. **Clashes reach the GUI** (our own choice): `CaptureFlow` gets a new `hotkey_clash = Signal(str)` with
   readable text, e.g. "F11 is used by another app; Window capture has no global hotkey. Choose another key
   in Shortcuts." The main window shows it like `status`. The failed action gets an in-window `QShortcut`
   so it still works while SnapDoc has focus. When the tester changes a key (cards 76-77), the new key is
   tried first; if it clashes, the warning names it and **the old key stays**.
4. **Other platforms and fallbacks:** macOS/Linux keep pynput `GlobalHotKeys` exactly as today. If
   `available()` is false or `register()` raises (not a clash), Windows also falls back to pynput; if pynput
   fails too, the in-window `QShortcut`s stay. The recorder's **click** source stays on pynput's mouse
   listener: it needs mouse clicks, which `RegisterHotKey` can't see. Its F8 toggle is a key, so it should
   move to `hotkey_win` too (see open question).
5. **Testing:** `parse`/`label` and the key table are pure and tested on Linux. `register()` takes a fake
   `user32` object (a seam) that records calls and can answer "fail with 1409", so clash handling and
   stop/unregister order are tested everywhere. One smoke test registers and unregisters an unusual key
   (e.g. Ctrl+Alt+Shift+F20) and is skipped on non-Windows. The Windows build's `--self-test` can do the
   same, so the installer artifact proves the real API works.
6. **Defaults:** F9, F10, Shift+F10, F11 stay the default keys (the owner's answer). No owner decision changes.

Threat model (STRIDE, short): *Information disclosure* — option (a)'s low-level hook sees every keystroke;
`RegisterHotKey` only gets `WM_HOTKEY` for the combos SnapDoc registered (**[Standard: WM_HOTKEY]** is posted
only for registered hotkeys), so on Windows SnapDoc stops seeing passwords it never needed. No key text is
logged. *Denial of service* — another app grabbing SnapDoc's key → reported (1409) instead of silent.
*Spoofing* — another app can't fake our hotkey without posting messages to our thread (**Likely**; same
desktop processes could, which is outside our threat model).

## Consequences
- Cards 76-77 build on it: roughly, the module and its wiring in `capture_flow.py`, then the Shortcuts
  page, presets and the conflict warning.
- Easier: honest clash messages; F10/F11/Shift+F10 stop leaking into the app under test (to be checked by
  the owner on Windows, G1 "Done when"); fewer keystrokes seen by SnapDoc.
- Harder: two hotkey code paths (Windows ctypes, pynput elsewhere) to keep in step; ctypes mistakes show up
  only on Windows, so the skipped-elsewhere smoke test and `--self-test` matter.
- Unchanged: packaging (stdlib only), the recorder's click listener, the default keys.
- Revisit with a new ADR if Qt gains a supported global-shortcut API SnapDoc can use, if SnapDoc ships as
  MSIX, or if the owner's Windows test shows keys still reaching the app under test.
- Open question for the owner: should the recorder's F8 toggle use `hotkey_win` in card 76 as well
  (proposed: yes, same reasons)?
