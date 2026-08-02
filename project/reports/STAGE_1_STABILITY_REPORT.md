# Stage 1 — Stability and Architecture

## Scope

This stage stabilizes the existing bot before adding the new home dashboard.

## Implemented

- Split configuration into database, runtime, Telegram and scheduler groups.
- Database configuration can now be loaded independently from Telegram credentials.
- Centralized the Algeria reading-day boundary policy.
- Added explicit helpers for late completion and next-midnight calculations.
- Restored and hardened `NotificationService.important_event`.
- Expired Telegram callback queries no longer break completed business operations.
- Added database/runtime health checks and a command-line health script.
- Added real tests for ORM mapping, migrations, time boundaries, configuration and notifications.
- Sanitized `.env.example`; no real token remains in the project example.
- Moved obsolete root-level copies into `project/legacy/root-files/` for safe comparison.

## Commands

```powershell
pip install -r requirements-dev.txt
python -m pytest -q
python health_check.py
python smoke_test.py
alembic heads
alembic current
python main.py
```

## Acceptance criteria

- One Alembic head.
- ORM mappers configure without errors.
- 23:59:59 is on time and next-day 00:00 is late.
- Expired callback acknowledgements are ignored safely.
- Health checks pass against the configured database.
- Existing database is not deleted or recreated.
