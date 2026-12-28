## Changelog
- **Replace screenshot:** a crop on the old picture is now removed when the new one has a different size, so it isn't cut to a sliver.

## Learning
Data tied to the old picture (card 123)
A crop is saved as "keep this rectangle", measured in the pixels of one particular screenshot. The picture
file is never cut, so the rectangle stays in the step's data. Swap in a picture of another size and the
same numbers can point at a tiny corner, or outside it. When you replace something, check what else was
measured against it: marks and crop are (so they are removed), but "shrink to at most 1000 px wide" is
not (so it stays). A test that reproduces the bug is written first and seen to fail, which shows it really
checks the fix.
