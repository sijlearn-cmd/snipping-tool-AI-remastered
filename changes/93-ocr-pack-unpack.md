## Changelog
- **Find sensitive data works after the download:** the text-recognition pack is now unpacked after it is downloaded, so SnapDoc finds it and stops asking you to download it again. Testers who already have the files only need to click download once more; nothing is fetched.

## Learning
A wheel is a zip file (card 93)
A Python `.whl` is a zip with a different name. Downloading it is not enough: it must be unpacked into a folder Python can import from. When unpacking any zip, refuse paths that start with `/` or contain `..`, or a bad file could write outside the folder (zip-slip). Unpacking into a `.part` folder and renaming it at the end means a half-finished job is never used.
