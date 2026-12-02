## Changelog
- **Export JSON button:** a "JSON" button after Markdown in the toolbar saves the run as a `.json` file plus an `images/` folder, for scripts and test-management tools. The User Guide now lists all five export formats.

## Learning
Data-driven toolbars (card 38)
Adding an export format took one line each in `FORMATS`, `MAIN_TOOLBAR`, the handler map and the icon table, with no new logic, because the toolbar and export dialog are driven by data tables.
