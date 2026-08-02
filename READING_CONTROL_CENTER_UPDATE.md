# Algeria Reads - Reading Control Center

This release extends the existing reading administration module without adding database columns or migrations.

## Added

- Richer reading details screen.
- Pause/resume completion acceptance.
- Explicit end-reading confirmation.
- Reading sources management: replace with text, link, image, or document; clear sources.
- Republish a published reading as a new Telegram post while keeping the old post intact.
- Expanded reading statistics using actual reading logs and distributed XP.
- Audit-log entries for all new administration actions.

## Installation

1. Back up your current project and database.
2. Replace the project files with this release.
3. No Alembic migration is required.
4. Run:

```powershell
python smoke_test.py
python main.py
```
