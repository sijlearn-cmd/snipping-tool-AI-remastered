## Changelog
- **Quick card after each capture:** a small always-on-top card appears in the screen corner with the thumbnail, a caption box, Pass, Fail, Mark up and Undo capture. It never takes focus and fades after 6 seconds unless the pointer is over it or the caption box is in use. Turn it off under ⋯ › Show quick card after capture.

## Learning
Windows that don't steal focus (card 86)
A Qt tool window with `WA_ShowWithoutActivating` and the always-on-top flag can pop up over another program without changing which window is active. A single-shot QTimer closes it, and tests call the timer's `timeout` signal directly instead of waiting 6 seconds.
