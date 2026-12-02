## Changelog
- **Copy to clipboard:** right-click a step (or press Ctrl+C in the step list) to copy its image with marks, or its caption, ready to paste into Jira, Teams, Paint or Word.

## Learning
The clipboard (card 14)
The clipboard is a shared holding area the operating system gives every app. Qt reaches it through `QGuiApplication.clipboard()`: `setImage` puts a picture there and `setText` puts text. We first draw the step with its marks (`render_step`), so what you paste matches the report.
