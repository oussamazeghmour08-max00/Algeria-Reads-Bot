# Sprint 1.3A Hotfix

This patch fixes the Dashboard model/renderer mismatch introduced while merging Sprint 1.2 and Sprint 1.3A.

## Fixed

- `DashboardRenderer.render()` can be called from the class or an instance.
- Renderer uses the current `DashboardSnapshot.reader` API.
- `ReadingWidget` uses `DashboardSnapshot.reading` instead of the removed `post` field.
- Reading widget tests now use `ReaderSummary`, `ChallengeSummary`, and `ReadingSummary`.
- Added regression tests for both renderer call styles.

## Install

Copy the patch contents over the project root. No migration is required.

## Verify

```powershell
python -m pytest -q
python health_check.py
python smoke_test.py
alembic current
python main.py
```

Expected pytest result for the merged source used to build this patch:

```text
27 passed, 2 skipped
```
