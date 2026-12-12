"""Owner check for card 110: what does Windows UI Automation say about the controls I click?

Run `python scripts/uia_probe.py` on Windows, then click 10 times (a button, a drop-down, a text box in
Chrome or Edge, and in a desktop app). For each click it prints the control SnapDoc found
(`ElementInfo`) and the caption SnapDoc would write for it, then it exits.

It reads no typed text: only the control's name, kind, password flag and check-box state. Keys are never
listened to. Post the printed output on the pull request.
"""

from __future__ import annotations

import argparse
import sys
import threading

CLICKS = 10


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            f"Click {CLICKS} times anywhere on screen. For each click this prints the control under the "
            "pointer (name, kind, container, password flag) and the caption SnapDoc would write. "
            "It reads no typed text and never listens to the keyboard."
        )
    )
    parser.add_argument("--clicks", type=int, default=CLICKS, help="how many clicks to read before exiting")
    args = parser.parse_args(argv)

    if sys.platform != "win32":
        print("This probe only works on Windows (UI Automation).")
        return 1

    from pynput import mouse  # imported late so --help works without a display

    from snapdoc import captioning, element_info

    done = threading.Event()
    count = 0

    def on_click(x: int, y: int, button: object, pressed: bool) -> bool | None:
        nonlocal count
        if not pressed:
            return None

        # Look up on a separate thread: a mouse hook must return quickly.
        def look() -> None:
            nonlocal count
            info = element_info.element_at(int(x), int(y), timeout_s=1.0)
            count += 1
            print(f"{count}. ({x}, {y}) {info}")
            print(f"   caption: {captioning.click_caption(info)}")
            if count >= args.clicks:
                done.set()

        threading.Thread(target=look, daemon=True).start()
        return None

    print(f"Click {args.clicks} times. Waiting...")
    with mouse.Listener(on_click=on_click):
        done.wait()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
