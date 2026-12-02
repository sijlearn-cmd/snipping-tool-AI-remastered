## Changelog
- **Recorder mode:** press F8 (or the Record button) and every left click outside SnapDoc becomes a step with a green click marker and the caption "Click in <window title>". Clicks within 0.7 s of the last one and clicks on SnapDoc itself are ignored; the status bar shows a red dot and the step count. Windows only for now.

## Learning
Hiding the OS behind a small interface (card 21)
The mouse hook is real only on Windows, so `recorder.py` describes it as a tiny `ClickSource` (start, stop). The app uses pynput; tests use a fake that just calls the callback, so the click rules can be tested anywhere.
