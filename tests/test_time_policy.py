from datetime import date, datetime
from zoneinfo import ZoneInfo

from app.utils.time import (
    challenge_day_number,
    challenge_reading_date,
    is_late_completion,
    reading_day_bounds,
    seconds_until_next_reading_day,
)

ALGIERS = ZoneInfo("Africa/Algiers")


def test_reading_day_bounds_cover_whole_day() -> None:
    start, end = reading_day_bounds(date(2026, 8, 1))
    assert start.hour == 0 and start.minute == 0 and start.second == 0
    assert end.hour == 23 and end.minute == 59 and end.second == 59
    assert start.tzinfo == ALGIERS


def test_completion_is_on_time_until_last_microsecond() -> None:
    reading_date = date(2026, 8, 1)
    assert not is_late_completion(
        reading_date,
        datetime(2026, 8, 1, 23, 59, 59, 999999, tzinfo=ALGIERS),
    )


def test_completion_is_late_at_next_midnight() -> None:
    reading_date = date(2026, 8, 1)
    assert is_late_completion(
        reading_date,
        datetime(2026, 8, 2, 0, 0, 0, tzinfo=ALGIERS),
    )


def test_seconds_until_midnight() -> None:
    value = seconds_until_next_reading_day(
        datetime(2026, 8, 1, 23, 59, 30, tzinfo=ALGIERS)
    )
    assert value == 30


def test_challenge_day_round_trip() -> None:
    start = date(2026, 8, 1)
    assert challenge_reading_date(start, 30) == date(2026, 8, 30)
    assert challenge_day_number(start, date(2026, 8, 30)) == 30
