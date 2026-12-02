## Changelog
- **Crop:** drag the new Crop tool over a screenshot to keep only that part in the report; "Reset crop" brings the whole image back. The original PNG is never changed.

## Learning
Order of operations (card 15)
Crop and Resize are both stored as data and applied to a copy of the image. Crop must run first (cut the part you want, then shrink it), so each operation has an `order` number and `apply_all` sorts by it, whatever order they were added in.
