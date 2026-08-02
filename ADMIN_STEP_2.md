# Algeria Reads v1.5 - Step 2

This update turns the unified admin foundation into an interactive control panel.

## Added
- Live dashboard summary: users, today's post, today's completions, maintenance state.
- Editable settings grouped by reading, points, notifications, and system.
- Validation for integer values and HH:MM time values.
- Boolean settings toggled directly from buttons.
- Admin management: add, inspect, change role, activate/deactivate, and delete.
- Owner protection: the owner cannot be deleted, disabled, or demoted.
- Role permission display and permission checks on management pages.
- Maintenance-mode control page.
- Audit records for setting, maintenance, and admin changes.
- FSM states for safe multi-step admin input.

## Install
1. Back up `data/algeria_reads.db`.
2. Copy the update files over the current project.
3. Run `alembic upgrade head`.
4. Start with `python main.py`.
5. Open `/admin`.

No new database migration is required beyond Step 1. Newly introduced default settings are inserted automatically during startup.
