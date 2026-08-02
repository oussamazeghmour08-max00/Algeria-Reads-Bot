# Achievement Core installation

Copy the patch contents over the project root. The achievement tables and migration
must already be installed at Alembic head `l2b3c4d5e6f7`.

Run:

```powershell
python -m pytest -q
python health_check.py
python smoke_test.py
alembic current
```

This patch adds the repository, idempotent seed, core grant service, and tests. It
does not yet connect achievements to reading completion or Telegram UI.
