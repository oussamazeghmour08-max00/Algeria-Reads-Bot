# Algeria Reads - Unified Admin Foundation

This update adds the first stabilization step:

- Unified admin dashboard under `app/admin/`
- Database-backed bot settings
- Database-backed admins and roles
- Permission service
- Administrative audit-log model and service
- Automatic owner/admin bootstrap from `ADMIN_IDS`
- Alembic migration `e5b6c7d8a9f0`

## Installation

1. Back up `data/algeria_reads.db`.
2. Copy the updated project files over the current project.
3. Run:

```bash
alembic upgrade head
python main.py
```

The first ID in `ADMIN_IDS` becomes the owner. Other IDs become general administrators.

The current step intentionally displays settings and administrators but does not yet allow editing them. Editing controls are the next step after testing this foundation.
