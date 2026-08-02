# Sprint 1.3E — Dashboard UI/UX and Telegram Stability

## Goal
Improve the visual hierarchy of the user dashboard and prevent stale Telegram callback queries from producing unhandled errors.

## Changes
- Compact hero header and shorter dashboard copy.
- Wider progress bars and clearer visual separation between widgets.
- More concise reading, profile, progress, streak, ranking, countdown, and smart-card widgets.
- Priority-based dashboard keyboard without changing callback identifiers.
- Shared safe Telegram helpers for callback acknowledgement, message edits, and message deletion.
- User handlers now acknowledge callback queries through the safe helper.

## Compatibility
- No database schema changes.
- No Alembic migration.
- Existing callback identifiers remain unchanged.
- Existing dashboard snapshot and service contracts remain unchanged.

## Verification
- `python -m pytest -q`
- `python health_check.py`
- `python smoke_test.py`
- `alembic current`
- Manual checks for `/start`, refresh, statistics, ranking, and completing a reading.
