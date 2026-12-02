## Changelog
- **Word contents list:** with "table of contents" on, the Word report gets a "Contents" page listing every step as a link to its heading. Entries are pre-filled, so apps that don't update fields (LibreOffice, viewers) still show them; Word refreshes the page numbers when it opens the file.

## Learning
Fields with a saved result (card 34)
A Word "field" such as a table of contents has two parts: the instruction (`TOC ...`) and the last result it computed. Apps that don't run fields show the saved result, so we write it ourselves. `w:updateFields` in settings.xml asks Word to recompute it on open.
