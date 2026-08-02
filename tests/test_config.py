import pytest

from app.core.config import _parse_int, get_database_settings, get_runtime_settings


def test_database_settings_do_not_require_telegram_credentials() -> None:
    assert get_database_settings().url.startswith("sqlite+")


def test_runtime_defaults_are_valid() -> None:
    runtime = get_runtime_settings()
    assert runtime.timezone == "Africa/Algiers"
    assert runtime.reading_points >= 0
    assert runtime.late_reading_points >= 0


def test_integer_range_validation() -> None:
    with pytest.raises(RuntimeError):
        _parse_int("60", "MINUTE", minimum=0, maximum=59)
