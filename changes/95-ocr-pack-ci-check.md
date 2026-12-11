## Changelog
- **Windows build checks the real text-recognition pack:** the build now downloads the real pack and reads an email address from a test image with the built app, so a broken download or unpack is caught before a tester installs it. (CI only; the app is unchanged.)

## Learning
End-to-end check on the real platform (card 95)
Every unit test uses a fake text-recognition engine, so none of them could notice a broken download. One slow test on the real target (Windows, the built exe) catches what fakes cannot. It is opt-in (`--ocr`) and the pack is cached, so it costs little.
