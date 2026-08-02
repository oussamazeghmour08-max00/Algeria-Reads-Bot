from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from app.core.config import runtime_settings

DEFAULT_TIMEZONE = "Africa/Algiers"


def get_timezone() -> ZoneInfo:
    timezone_name = runtime_settings.timezone or DEFAULT_TIMEZONE
    try:
        return ZoneInfo(timezone_name)
    except ZoneInfoNotFoundError as error:
        raise RuntimeError(f"المنطقة الزمنية غير صالحة: {timezone_name}") from error


def get_now() -> datetime:
    """Return the current timezone-aware project time."""
    return datetime.now(get_timezone())


def get_today() -> date:
    """A reading day runs from 00:00:00 through 23:59:59 in project time."""
    return get_now().date()


def reading_day_bounds(reading_date: date) -> tuple[datetime, datetime]:
    """Return inclusive local bounds for one reading day."""
    timezone = get_timezone()
    start = datetime.combine(reading_date, time.min, tzinfo=timezone)
    end = datetime.combine(reading_date, time.max, tzinfo=timezone)
    return start, end


def is_late_completion(reading_date: date, completed_at: datetime | None = None) -> bool:
    """A completion becomes late exactly at 00:00 of the following local day."""
    moment = completed_at or get_now()
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=get_timezone())
    else:
        moment = moment.astimezone(get_timezone())
    return moment.date() > reading_date


def seconds_until_next_reading_day(moment: datetime | None = None) -> int:
    now = moment or get_now()
    if now.tzinfo is None:
        now = now.replace(tzinfo=get_timezone())
    else:
        now = now.astimezone(get_timezone())
    next_midnight = datetime.combine(now.date() + timedelta(days=1), time.min, tzinfo=get_timezone())
    return max(int((next_midnight - now).total_seconds()), 0)


def challenge_day_number(start_date: date, current_date: date | None = None) -> int:
    target = current_date or get_today()
    return (target - start_date).days + 1


def challenge_reading_date(start_date: date, day_number: int) -> date:
    if day_number < 1:
        raise ValueError("رقم اليوم يجب أن يكون 1 أو أكبر.")
    return start_date + timedelta(days=day_number - 1)
