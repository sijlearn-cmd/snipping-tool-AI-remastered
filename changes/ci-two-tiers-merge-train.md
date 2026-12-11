## Changelog
- **Cheaper CI:** pull requests run quick checks only (lint, types, tests on Python 3.12; none on drafts or docs-only PRs). The full set (three Python versions, real OCR tests, Windows build) runs on `main` and on the merge train's `integration/**` batch. Each push runs once instead of twice, and a newer push or merge cancels the older run. To build one PR's installer, use Actions → build-windows → Run workflow.

## Learning
Two-tier CI (owner request, 2026-12-11)
Quick checks on every PR give fast feedback; the slow, expensive ones (Windows, every Python version) run once on the combined batch just before merging. That's how merge queues and big teams keep main strict without paying for the full suite on every push.
