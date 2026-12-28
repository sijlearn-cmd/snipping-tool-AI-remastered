## Changelog
- **Fix: each Markdown and JSON report has its own pictures folder.** Saving a second report in the same
  place no longer replaces the first report's screenshots. The folder is now `<report name>_md_images/` or
  `<report name>_json_images/` instead of `images/` (scripts that hard-code `images/` need to read the
  `image` value instead). Old `images/` folders are left alone, and only `step_NN.png` files are replaced.

## Learning
Don't share output folders (card 120)
Two reports writing to one `images/` folder silently overwrote each other. Name a folder after the file it
belongs to, delete only files your program certainly made, and percent-encode names in links (a space
becomes `%20`) so they still work.
