# 0004. Local text recognition (OCR) engine and download

- Status: accepted            (later "superseded by NNNN")
- Date: 2026-12-09
- Decided by: owner, with the architect agent (card 63; gap G4 in `docs/SHAREX_GAP_ANALYSIS.md`)
- Owner, 2026-12-09: no size limit on the optional OCR download; ~95 MB accepted

## Context
Round 9 (privacy first) adds "Find sensitive data": SnapDoc reads the text in each screenshot and proposes
Redact marks over emails, phone numbers, card numbers, IBANs and keys (cards 64-71). That needs an OCR engine.
The owner's answers (gap analysis §8): optional downloads of about 10-90 MB are OK; privacy comes first.
Limits: the Windows build is already about 220 MB; the SnapDoc repo is private, so it can't host public
downloads; the app is a PyInstaller folder (Python 3.12, `build-windows.yml`), not an MSIX package.

## Options
1. **RapidOCR** (PaddleOCR's PP-OCR models run with ONNX Runtime; the model family ShareX 22.5 switched to).
   - Good: made for screen text and many languages; pure pip install; models ship inside the
     `rapidocr_onnxruntime` wheel, so there is no second model host; runs on any CPU, offline.
   - Bad: large. Its dependency chain pulls in OpenCV (47.8 MB) and NumPy (12.6 MB) on top of ONNX Runtime.
   - Licences: code Apache-2.0 (RapidOCR), MIT (ONNX Runtime), Apache-2.0 (OpenCV), BSD-3 (NumPy,
     Shapely), MIT (pyclipper). **Models:** PP-OCR models, Apache-2.0 (PaddleOCR repo).
2. **Windows.Media.Ocr** (built into Windows 10/11).
   - Good: 0 MB; fast; uses the Windows language packs already installed.
   - Bad: Microsoft's docs say it is supported only for apps with package identity; SnapDoc has none.
     Calling it from an unpackaged app may work today and break in an update, unsupported. Windows only,
     so it can't run in CI or in a Linux container. Quality depends on the tester's language packs.
   - Licence: part of Windows (no extra licence); models are Microsoft's, not redistributable.
3. **Tesseract 5** (classic open-source OCR).
   - Good: small (one native program plus an English model of a few MB); mature.
   - Bad: tuned for printed pages; weaker on small, anti-aliased UI text and dark themes (needs
     pre-processing); a separate native program to install and update.
   - Licences: code Apache-2.0; models (`tessdata`) Apache-2.0.
4. **A cloud OCR service** (Azure, Google). Rejected at once: screenshots would leave the PC (privacy first).

**Measured on 2026-12-09** by running `python scripts/ocr_spike.py --save out/` in a cloud session.
Machine: a Linux container, 4 CPU cores (Intel Xeon @ 2.30 GHz), no GPU, Python 3.13. This is **not the
owner's Windows PC**, so speeds there may differ. The script draws three made-up 1920 x 1080 screenshots
(text at 11, 13 and 16 px; light and dark) and checks how many sensitive-looking values are read exactly.

| Engine | Values read exactly | Seconds per image | Install size |
|---|---|---|---|
| RapidOCR 1.x (onnxruntime) | 100% | 0.61 | 442 MB |
| RapidOCR 3.x | not installed | - | - |
| Tesseract | not installed | - | - |
| Windows.Media.Ocr | not installed | - | - |

What the numbers say, in plain words:
- **Accuracy:** RapidOCR read every value exactly, including the 11 px and 13 px screens. The 80% bar at
  13 px is met, so this decision stays open for no reason.
- **Speed:** 0.61 s per 1920 x 1080 image (average over the three screens; the whole run, including model
  loading, took about 3.3 s). The **3 s per image budget is met** with a wide margin on this 4-core CPU.
- **Size:** 442 MB is the size of the packages `pip` installed in this container (ONNX Runtime, OpenCV
  and NumPy for Linux, Python 3.13), counted by the script. It is **not** the Windows pack of about 95 MB
  in the Decision below, which is read from PyPI file sizes and was not measured here.
- **Version:** `pip` chose `rapidocr_onnxruntime` 1.2.3 here (Python 3.13). The Decision pins 1.4.4 for
  Python 3.12 (cp312). The pinned version was not run, so card 66 should repeat the spike with it.
- Not measured: RapidOCR 3.x, Tesseract and Windows.Media.Ocr (not installed here; Windows OCR cannot run
  in Linux).

## Decision
1. **Engine:** RapidOCR with ONNX Runtime (`rapidocr_onnxruntime` 1.4.4, PP-OCR models inside).
   Windows.Media.Ocr is not used (unsupported for unpackaged apps); Tesseract stays a fallback idea only.
2. **Installer vs download:** the installer adds **0 MB** (only SnapDoc's own `snapdoc.ocr` code, a few kB).
   The OCR pack is **downloaded on first use: about 95 MB** (12 wheels below). Biggest parts: OpenCV 47.8,
   ONNX Runtime 16.7, RapidOCR + models 14.9, NumPy 12.6 MB. A later card may drop OpenCV (about −48 MB)
   with an own pre/post-processing step, since UI text is level; not now.
3. **Host, pins, hashes, folder:** wheels come from PyPI's public file host (`files.pythonhosted.org`),
   pinned by exact file name, each checked against its SHA-256 before use (a mismatch deletes the file).
   No SnapDoc-hosted file is needed. Files are unzipped to `%LOCALAPPDATA%\SnapDoc\ocr\<pack version>\`
   (macOS/Linux: `~/.local/share/SnapDoc/ocr/...`), a per-user folder; nothing needs admin rights.
   The pins must match the build's Python (cp312); a Python bump is a new pack version.
   Unpacked to `<folder>/site`; card 93.

   | File (win_amd64) | MB | SHA-256 |
   |---|---|---|
   | rapidocr_onnxruntime-1.4.4-py3-none-any.whl | 14.9 | 971d7d5f223a7a808662229df1ef69893809d8457d834e6373d3854bc1782cbf |
   | onnxruntime-1.32.0-cp312-cp312-win_amd64.whl | 16.7 | efe7456952c243a05a53d5b8732953625144642c2f3989094277f6217f0c0c40 |
   | opencv_python_headless-5.1.0.95-cp37-abi3-win_amd64.whl | 47.8 | 2fd11ce2e88feb28869ad5762a31546ce0062e7c55c130c425ccd3918a19e4fa |
   | numpy-2.5.5-cp312-cp312-win_amd64.whl | 12.6 | 919eb420662b0b4ba34889df503f3d5329775b0c1d5f7e5f5af4fba8315b1e30 |
   | shapely-2.2.0-cp312-cp312-win_amd64.whl | 1.8 | 90895df6542ae039fc6557dec6194e3509e883fbd6f5788e3c3e7a38fe46b257 |
   | pyclipper-1.4.0-cp312-cp312-win_amd64.whl | 0.1 | d1e5498d883b706a4ce636247f0d830c6eb34a25b843a1b78e2c969754ca9037 |
   | protobuf-7.36.2-cp310-abi3-win_amd64.whl | 0.5 | a300819d441e078a5608c0d3c709796bb548136058fda017ae51d425b44fd353 |
   | pyyaml-6.0.4-cp312-cp312-win_amd64.whl | 0.2 | 131d11bd9b60d705a6388366d77ed67850995a4d2be85fe149785a257c17e531 |
   | packaging-26.4-py3-none-any.whl | 0.1 | 81383611a09c1bc0b08b76e0fd5829d7c6824c65b27a6aee339da133f4233ea2 |
   | tqdm-4.70.1-py3-none-any.whl | 0.1 | c293e525e6fef9c20e8728fd4612df02a0aa31bb5fe91ecd93e123b1b7bffa73 |
   | flatbuffers-25.12.19-py2.py3-none-any.whl | 0.03 | 7634f50c427838bb021c2d66a3d1168e9d199b0607e6329399f04846d42e20b4 |
   | six-1.17.0-py2.py3-none-any.whl | 0.01 | 4721f391ed90541fddacab5acf947aa0d3dc7d27b2e1e8eda2be8970586c3274 |

   The list lives in code as data (`snapdoc/ocr_pack.py`, card 67), and a test checks it matches this table.
4. **No network or blocked host:** the download is never retried silently. The tester sees one plain
   message: "Text recognition needs a one-time download (about 95 MB) from files.pythonhosted.org, which
   could not be reached. Ask IT to allow it, or copy the files into this folder: [Open folder]". SnapDoc
   then checks the copied files' SHA-256 the same way. Without the pack, every other feature works and
   "Find sensitive data" stays disabled with a tooltip.
5. **Interface** (Qt-free, in `src/snapdoc/ocr.py`):
   - `available() -> bool`: the pack is present, verified and imports; never touches the network.
   - `recognize(img: PIL.Image.Image, models: Path | None = None) -> list[TextBox]`: `TextBox` from
     `snapdoc.ocr_types` (card 64), boxes in screenshot pixels. `models=None` uses the downloaded pack.
   - Time budget: **≤ 3 s per 1920 × 1080 screenshot** on a 4-core laptop CPU, run off the GUI thread;
     the first call may take ≤ 5 s more to load models. Our own target, to be checked by the spike (card 66).
6. **Tests:** unit tests use a fake engine (`tests/conftest.py` fixture returning fixed `TextBox`es), so the
   normal suite never needs the pack. One extra CI job (Linux, Python 3.12) installs the real engine with pip
   and runs tests marked `ocr` plus `scripts/ocr_spike.py`; those tests skip when the engine is missing.
   The Windows build job checks the download code with a local folder, not the internet.
7. **Privacy:** no screenshot, text or result ever leaves the PC. The only network use is the pack download
   that the tester starts with a button, to one named host. No telemetry, no cloud OCR. OCR text is kept
   in the session only when a later card says so, and never in exports unless the tester turns it on.

Threat model (STRIDE, short): *Tampering* — a changed or swapped wheel → pinned names + SHA-256, HTTPS.
*Information disclosure* — screenshots sent out → no network in `recognize`; a test blocks sockets during it.
*Elevation of privilege* — code loaded from a writable folder → per-user folder, hashes checked on every
start before the folder is added to `sys.path`. *Denial of service* — a huge image → scale to ≤ 1920 px wide first.

## Consequences
- Cards 64-71 build on `available()` / `recognize()`; card 66 writes the engine module, card 67 the downloader; card 66 also pastes the measured table.
- The pack is about 95 MB; the owner removed the earlier "about 10-90 MB" limit and accepted it (2026-12-09).
  The slimmer no-OpenCV pack stays an optional later card.
- Updating RapidOCR or ONNX Runtime is a pack-version bump with new hashes; old pack folders are deleted.
- PyInstaller is not used for the pack, so the main build stays about 220 MB and `snapdoc.spec` is unchanged.
- If Microsoft supports Windows OCR for unpackaged apps later, or SnapDoc ships as MSIX, write a new ADR.
