## Changelog
- **Smart captions in the installed app:** the Windows build now generates and bundles the UI Automation wrapper, and `--self-test` fails with a clear "UI Automation" message if it can't load.

## Learning
Frozen apps and generated code (card 111)
Some libraries write code the first time they run (comtypes writes its Windows UI Automation wrapper). A packaged app may not be able to, so the build makes it first and bundles it, and the self-test proves it loads.
