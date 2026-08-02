# Sprint 1.3A Hotfix

## Goal

Restore compatibility between Dashboard Core and ReadingWidget after the snapshot API changed from `profile/post` to `reader/reading`.

## Changes

- Standardized rendering on the current DashboardSnapshot API.
- Restored class-style renderer invocation used by handlers.
- Added regression coverage.

## Database

No schema changes and no Alembic migration.
