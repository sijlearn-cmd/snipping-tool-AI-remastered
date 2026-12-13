"""Owner check for card 110: what does Windows UI Automation say about the controls I click?

Run `python scripts/uia_probe.py` on Windows, then click 10 times (a button, a drop-down, a text box in
Chrome or Edge, and in a desktop app). For each click it prints the control SnapDoc found
(`ElementInfo`) and the caption SnapDoc would write for it, then it exits on its own.
Clicks inside the window you started it from are ignored.

It reads no typed text: only the control's name, kind, password flag and check-box state. Keys are never
listened to. Post the printed output on the pull request.
"""

from __future__ import annotations

import argparse
import queue
import sys
import time
from collections.abc import Callable
from typing import Any

CLICKS = 10
SETTLE_S = (
    0.5  # let the click take effect before asking: Chrome shows a check box's new state after ~0.1-0.5 s
)


def read_clicks(
    clicks: queue.Queue[tuple[int, int]],
    total: int,
    lookup: Callable[[int, int], Any],
    caption: Callable[[Any], str],
    own_window: Callable[[], bool],
    extra: Callable[[int, int], str] | None = None,
    out: Callable[[str], None] = print,
    settle_s: float = SETTLE_S,
) -> int:
    """Print the control and caption for `total` clicks taken from the queue; return how many were printed.

    Clicks made in the window the probe was started from (`own_window()`) are skipped and not counted.
    Everything runs on the calling thread, so output appears at once and nothing is left running at exit.
    """
    shown = 0
    while shown < total:
        try:
            x, y = clicks.get(timeout=0.25)  # a short wait keeps Ctrl+C working
        except queue.Empty:
            continue
        time.sleep(settle_s)
        if own_window():
            continue
        shown += 1
        info = lookup(x, y)
        out(f"{shown}. ({x}, {y}) {info}")
        out(f"   caption: {caption(info)}")
        if extra is not None:
            out(extra(x, y))
    return shown


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            f"Click {CLICKS} times anywhere on screen. For each click this prints the control under the "
            "pointer (name, kind, container, password flag) and the caption SnapDoc would write, then "
            "it exits. Clicks in the window you started it from are ignored. "
            "It reads no typed text and never listens to the keyboard."
        )
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="also print the UIA control type id and name of the control and its 3 parents",
    )
    parser.add_argument(
        "--settle",
        type=float,
        default=SETTLE_S,
        help="seconds to wait after a click before asking (default 0.5)",
    )
    parser.add_argument("--clicks", type=int, default=CLICKS, help="how many clicks to read before exiting")
    args = parser.parse_args(argv)

    if sys.platform != "win32":
        print("This probe only works on Windows (UI Automation).")
        return 1

    from pynput import mouse  # imported late so --help works without a display

    from snapdoc import captioning, element_info, window_info

    seen: queue.Queue[tuple[int, int]] = queue.Queue()
    budget = args.clicks + 20  # the hook stops itself; extra clicks are only skipped ones

    def on_click(x: int, y: int, button: object, pressed: bool) -> bool | None:
        nonlocal budget
        if pressed:
            seen.put((int(x), int(y)))
            budget -= 1
            if budget <= 0:
                return False  # stop the listener
        return None

    def lookup(x: int, y: int) -> Any:
        return element_info.element_at(x, y, timeout_s=1.0)

    def chain(x: int, y: int) -> str:
        return f"   chain (type id, name): {element_info.control_chain(x, y)}"

    terminal = window_info.foreground_handle()
    print(f"Click {args.clicks} times (clicks in this window are ignored). Ctrl+C to stop early.", flush=True)
    listener = mouse.Listener(on_click=on_click)
    listener.start()
    try:
        read_clicks(
            seen,
            args.clicks,
            lookup,
            captioning.click_caption,
            lambda: terminal is not None and window_info.foreground_handle() == terminal,
            chain if args.debug else None,
            out=lambda line: print(line, flush=True),
            settle_s=max(0.0, args.settle),
        )
    except KeyboardInterrupt:
        pass
    finally:
        listener.stop()
        listener.join(2)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
