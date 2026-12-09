# 64 · Sensitive-data finder (no UI)

role: backend
depends: —
size: M

**Story:** As a tester, I want SnapDoc to spot emails, phone numbers, card numbers and secrets in a screenshot's text,
so that I don't miss one when I redact.
**Role:** backend · **Size:** M · **Depends on:** — · **Roadmap item:** — (Round 9: privacy and text, gap G4)

**Why:** [SHAREX_GAP_ANALYSIS.md](../SHAREX_GAP_ANALYSIS.md) §4 G4, points 2 and 3. This card is pure logic on text that
text recognition (card 66) will supply; it needs no OCR engine, so it runs beside card 63.

## Acceptance criteria
- [ ] `src/snapdoc/ocr_types.py`: frozen dataclass `TextBox(text: str, x: int, y: int, w: int, h: int, confidence: float = 1.0)`
      with `sub_box(start, end) -> tuple[int, int, int, int]`: the rectangle of `text[start:end]`, by each character's share
      of the width, widened by one character on each side and clamped to the box.
- [ ] Given `TextBox("Mail: jane@example.com", 100, 50, 220, 20)`, when `sub_box(6, 22)`, then the rectangle starts left of
      where "j" falls, ends at x 320, and is 20 high; given a span at the start, then x is never less than 100.
- [ ] `src/snapdoc/sensitive.py`: `DETECTORS` is data (an ordered registry: id, label, pattern, optional check), ids in this
      order: `email`, `card`, `iban`, `phone`, `ipv4`, `jwt`, `api_key`. `Finding(kind, label, text, x, y, w, h)` and
      `find_sensitive(boxes, kinds=None) -> list[Finding]`, sorted top to bottom, then left to right.
- [ ] Given "jane.doe@example.co.uk", then one `email` finding.
- [ ] Given "4111 1111 1111 1111" (passes the Luhn check), then one `card`; given "4111 1111 1111 1112" (fails), then no
      `card` and no `phone`.
- [ ] Given "GB82 WEST 1234 5698 7654 32" (valid IBAN, mod 97), then one `iban`; with one digit changed, none.
- [ ] Given "+44 20 7946 0958" or "(555) 123-4567", then one `phone`; given "2026-12-09", "12:45:30", "v1.32.0" or
      "1920 x 1080", then no `phone`.
- [ ] Given "192.168.1.20", then one `ipv4`; given "999.1.1.1", none.
- [ ] Given a token of three base64url parts starting `eyJ` (a JWT), then one `jwt`.
- [ ] Given "AKIAIOSFODNN7EXAMPLE", "ghp_" + 36 letters/digits, "sk-" + 32 letters/digits, or "xoxb-" + digits and letters,
      then one `api_key` each. The key shapes are a tuple of (name, pattern), so a new one is one line.
- [ ] Given one box holding two emails, then two findings, the first left of the second; given the same email in two boxes,
      then two findings, each inside its own box.
- [ ] Given `kinds=["email"]`, then only emails are returned; given an unknown kind, `ValueError`.
- [ ] Both files import no Qt and no OCR engine; each is under 300 lines. Findings are plain data, never saved by this module.
- [ ] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- docs/SHAREX_GAP_ANALYSIS.md (§4 G4 only)
- src/snapdoc/export/image_quality.py (`QUALITIES` only: how this project writes a data registry)

## Files to change
- src/snapdoc/ocr_types.py (new)
- src/snapdoc/sensitive.py (new)
- tests/test_ocr_types.py (new)
- tests/test_sensitive.py (new)

## Steps
1. Compile each pattern once. Email: a practical pattern, not full RFC 5322. Card: 13-19 digits with optional spaces or
   dashes, then Luhn. IBAN: 2 letters, 2 digits, 11-30 letters/digits (spaces allowed), then mod 97 = 1.
   Phone: optional +, 7-15 digits with spaces, dashes, dots or brackets; reject date, time, version and "W x H" shapes.
2. Run detectors in registry order; skip a match whose characters an earlier detector already took (card before phone).
3. Map each match's character span to `TextBox.sub_box`.

## Tests to add
- `tests/test_ocr_types.py`: `test_sub_box_covers_span`, `test_sub_box_clamped_to_box`
- `tests/test_sensitive.py`: one test per Given/When/Then line above (`test_email`, `test_card_luhn`, `test_iban_mod97`,
  `test_phone_and_not_dates`, `test_ipv4`, `test_jwt`, `test_api_keys`, `test_two_in_one_box`, `test_kinds_filter`,
  `test_registry_order`)

## Ready-to-paste prompt
```
Do card 64 (docs/tasks/64-sensitive-data-finder.md). Follow CLAUDE.md and the playbook, and use the developer agent.
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first, run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/64-sensitive-data-finder.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: sensitive-data finder (card 64)".
```
