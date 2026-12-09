# 63 · ADR 0004: local text recognition (OCR) engine and download

role: architect
depends: —
size: M

**Story:** As the owner, I want one recorded decision on which text-recognition (OCR) engine SnapDoc uses and how it
reaches testers' PCs, so that cards 66-71 build on it without guessing.
**Role:** architect · **Size:** M · **Depends on:** — · **Roadmap item:** — (Round 9: privacy and text, gap G4)

**Why:** [SHAREX_GAP_ANALYSIS.md](../SHAREX_GAP_ANALYSIS.md) §4 G4. Owner's answers (§8): optional downloads are OK;
privacy first. Facts found 2026-12-09 (check them again): `onnxruntime` 1.32 Windows wheel 16.7 MB;
`rapidocr_onnxruntime` 1.4.4 wheel 14.9 MB (models inside); `rapidocr` 3.10 wheel 27.3 MB; Microsoft's docs say
`Windows.Media.Ocr` is supported only for apps with package identity (SnapDoc is not an MSIX app); ShareX 22.5
switched to local PaddleOCR. The Windows build is already about 220 MB.

## Acceptance criteria
- [ ] Given `docs/adr/0004-local-ocr.md`, then it uses the layout of ADR 0002 (Status, Date, Decided by, Context,
      Options with good and bad points, Decision, Consequences) and decides all seven points:
      1. the engine;
      2. what ships in the installer and what is downloaded on first use, with sizes in MB;
      3. the download host(s), pinned versions, a SHA-256 per file, and the per-user folder the files go to
         (for example `%LOCALAPPDATA%\SnapDoc\ocr`); the SnapDoc repo is private, so it can't host public downloads;
      4. what happens with no network or a blocked host (a plain message plus a folder the tester can copy files into);
      5. the interface: `snapdoc.ocr.available() -> bool` and `snapdoc.ocr.recognize(img, models=None) -> list[TextBox]`
         (`TextBox` comes from card 64, `snapdoc.ocr_types`), plus a time budget per 1920 × 1080 screenshot;
      6. how tests run it: a fake engine for unit tests, and whether one CI job installs the real engine;
      7. privacy: no screenshot or text ever leaves the PC; the only network use is the download the tester starts.
- [ ] Given `scripts/ocr_spike.py`, when it runs with an engine installed, then it draws 3 made-up UI screenshots
      (Pillow text at 11, 13 and 16 px; light and dark) holding an email, a phone number, a card number, an IBAN and an
      API key, runs every installed engine, and prints per engine: share of those values read exactly (%), seconds per
      image, and install size. The ADR quotes this table.
- [ ] Given the options, then the ADR compares at least RapidOCR (ONNX), Windows.Media.Ocr and Tesseract, and says which
      were measured in this session and which were not (Windows OCR can't run in a Linux container).
- [ ] Given the licences, then the ADR names the licence of the engine code **and** of the model files.
- [ ] Given the decision would add more than 40 MB to the installer, or needs anything the owner hasn't approved (a cloud
      service, a paid licence), then the PR description says so in its first line ("Owner decision needed: …").
- [ ] `.claude/agents/architect.md` exists, copied from the playbook's `templates/agents/architect.md` (first architect card).
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- docs/SHAREX_GAP_ANALYSIS.md (§4 G4 and §8 only)
- docs/adr/0002-json-report-format.md (layout only)
- packaging/snapdoc.spec, pyproject.toml
- The playbook's `references/architecture.md` (ADR part) and `references/security.md` (threat model part)

## Files to change
- docs/adr/0004-local-ocr.md (new)
- scripts/ocr_spike.py (new; a developer script, not imported by the app)
- .claude/agents/architect.md (new, a copy)

## Steps
1. `pip install rapidocr_onnxruntime` (PyPI is reachable from cloud sessions). Try Tesseract only if
   `apt-get install -y tesseract-ocr` works. If a model host is blocked, stop and report the exact host (CLAUDE.md).
2. Write and run the spike; keep its output in the ADR.
3. Write the ADR with status "proposed" (accepted when merged). Keep it under ~150 lines, plain words.

## Tests to add
- None: a decision record and a developer script. The project checks must stay green.

## Ready-to-paste prompt
```
Do card 63 (docs/tasks/63-adr-local-ocr.md). Follow CLAUDE.md and the playbook, and use the architect agent
(copy it from the playbook's templates/agents/architect.md as the card says).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/63-adr-local-ocr.md (not CHANGELOG.md, not the board),
and open a PR titled "docs: ADR 0004 local OCR engine (card 63)".
```
