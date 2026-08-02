# Sprint 1.3B — Profile, Progress and Multilingual Names

## Goal
Extract the reader profile and challenge progress sections into reusable dashboard widgets, add lightweight performance metrics, and make Arabic, French and mixed-script names display safely in dashboards and leaderboards.

## Delivered
- `ProfileWidget` and `ProgressWidget`.
- Unicode NFC normalization and whitespace cleanup for display names.
- Removal of unsafe bidirectional override controls.
- First-strong directional isolation for Telegram HTML messages.
- Per-name LTR/RTL direction selection in leaderboard PNG cards.
- Dashboard build/render timing in debug logs.
- Regression tests for Arabic, French, and mixed names.

## Database
No migration and no schema change.

## Verification
- Python compile check passed.
- Test suite: 34 passed, 2 skipped in the build environment.
