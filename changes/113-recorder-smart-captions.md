## Changelog
- **Recorder captions:** each step recorded with **Record clicks** is now captioned from the control that was clicked, e.g. `Click “Add to Cart”`, instead of "Click in <window title>". When the control is unknown the caption is "Click here"; the window title is never used. With auto-captions off the caption is empty. The control's kind and name are kept as the step's caption source (session only, never exported).

## Learning
- **Do slow work beside the click, with a deadline.** The control lookup starts at once on a worker thread, in parallel with the 0.3 s settle wait, and the step is added when both are ready or after 0.9 s, whichever comes first. A token per click means a late answer for a step already added is simply dropped.
- Check boxes change state about 0.5 s after the click, so for check boxes the worker asks a second time at 0.5 s (total under 0.9 s).
- `recorder.caption_source` reuses `captioning._usable` so the stored source follows the same privacy rule as the caption (a name that looks like personal data is never stored).
