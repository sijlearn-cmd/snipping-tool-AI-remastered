# 130 · Find passwords, tokens and keys; fewer false phone numbers

role: backend
depends: —
size: M

**Story:** As a tester sharing screenshots, I want passwords and keys found and order numbers left alone, so that I can trust the search.

**Why:** Found in the app check: `password=...`, `Password: ...`, Bearer tokens, `sk_live_...`, AWS secret keys and IPv6 are missed. `Order 20261228001`, `Build 1234567` and `123-45-6789` are called phone numbers.

## Acceptance criteria
- [x] Given `password=x`, `Password: x`, `pwd: x`, then the value is found (the label is not redacted).
- [x] Given a Bearer token, an `sk_live_` key or an AWS secret key, then it is found.
- [x] Given an IPv6 address, then it is found; a time such as 12:30:45 is not.
- [x] Given `Order 20261228001` or `Build 1234567`, then no phone number is found.
- [x] Given `123-45-6789`, then it is reported as a US Social Security number, not a phone number.
- [x] Given every example the tests pass today, then they still pass.
- [x] Each new test was seen to fail before the change (say so in the PR).
- [x] ruff, ruff format, mypy (`--python-version 3.12` here), pytest pass.

## Files to read
- CLAUDE.md
- src/snapdoc/sensitive.py
- tests/test_sensitive.py

## Files to change
- src/snapdoc/sensitive.py
- tests/test_sensitive.py

## Tests to add
- One test per line above. Use made-up values only, never a real key.

## Ready-to-paste prompt
```
Do card 130 (docs/tasks/130-better-sensitive-search.md). Follow CLAUDE.md and the playbook, and use the developer agent (backend role).
Read CLAUDE.md, load the playbook skill, and read only the files in the card's "Files to read"; change only its "Files to change".
Write the tests it names first and see them fail, then change the code. Run ruff check . && ruff format --check . && mypy --python-version 3.12 && QT_QPA_PLATFORM=offscreen pytest -q,
tick the acceptance criteria, write your notes to changes/130-better-sensitive-search.md (not CHANGELOG.md, not the board),
and open a PR titled "feat: better sensitive-data search (card 130)".
```
