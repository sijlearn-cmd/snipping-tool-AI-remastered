## Changelog
- **Text-recognition setup says what happened:** the pop-up shows "Downloading 34 of 95 MB…", then "Unpacking…", then "Text recognition is ready" (OK, or closes after 1.5 s). If the engine can't start it shows the reason and the folder with an Open folder button, and never offers Download again.

## Learning
Check the result, not just the step (card 94)
A download that "succeeded" is not the same as a feature that works. The dialog now starts the engine once on the worker thread and reports the real reason if it fails, so the tester isn't left guessing.
