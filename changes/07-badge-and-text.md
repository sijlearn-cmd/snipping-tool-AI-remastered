## Changelog
- **Numbered badges and text labels:** new Badge tool (one click places the next number for that step, continuing after reopening) and Text tool (click, type in a small box, Enter places it, Esc cancels; empty text creates nothing). Text is drawn on a semi-opaque box and looks the same in the preview and every export.

## Learning
One-click tools and asking for input (card 07)
A `PointTool` turns a single click into a mark. When the mark needs typed text, the tool returns a small "request" (where was the click) instead of the mark, the editor shows a text box, and only when Enter is pressed does the request become a real mark. Esc throws it away, so nothing half-finished is saved.
