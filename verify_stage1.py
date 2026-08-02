"""Static checks for the Stage 1 stability release."""
from pathlib import Path

required = {
    "app/core/config.py": ["class DatabaseSettings", "class RuntimeSettings", "class _SettingsProxy"],
    "app/utils/time.py": ["def is_late_completion", "def reading_day_bounds", "def seconds_until_next_reading_day"],
    "app/services/notification_service.py": ["async def important_event", "query is too old"],
    "app/health/checks.py": ["run_health_checks", "SELECT 1"],
    "tests/test_orm.py": ["configure_mappers"],
    "tests/test_migrations.py": ["Expected one migration head"],
}
for filename, needles in required.items():
    text = Path(filename).read_text(encoding="utf-8")
    for needle in needles:
        assert needle in text, f"Missing {needle!r} in {filename}"

example = Path(".env.example").read_text(encoding="utf-8")
assert "REPLACE_WITH_YOUR_BOT_TOKEN" in example
assert "AAH7HQ" not in example
print("Algeria Reads Stage 1 static verification passed.")
