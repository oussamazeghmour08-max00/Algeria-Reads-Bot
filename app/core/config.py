from __future__ import annotations

from dataclasses import dataclass
import os

from dotenv import load_dotenv

from app.core.paths import BASE_DIR, DATABASE_PATH, ensure_runtime_directories

ENV_PATH = BASE_DIR / ".env"
load_dotenv(ENV_PATH)


def _parse_int(value: str, variable_name: str, *, minimum: int | None = None, maximum: int | None = None) -> int:
    try:
        parsed = int(value.strip())
    except (AttributeError, ValueError) as error:
        raise RuntimeError(f"{variable_name} يجب أن يكون رقمًا صحيحًا.") from error

    if minimum is not None and parsed < minimum:
        raise RuntimeError(f"{variable_name} يجب ألا يقل عن {minimum}.")
    if maximum is not None and parsed > maximum:
        raise RuntimeError(f"{variable_name} يجب ألا يزيد عن {maximum}.")
    return parsed


def parse_admin_ids(value: str) -> tuple[int, ...]:
    admin_ids: list[int] = []
    for item in value.split(","):
        item = item.strip()
        if not item:
            continue
        admin_ids.append(_parse_int(item, "ADMIN_IDS"))
    return tuple(admin_ids)


def parse_chat_id(value: str, variable_name: str) -> int:
    value = value.strip()
    if not value:
        raise RuntimeError(f"{variable_name} غير موجود داخل ملف .env")
    return _parse_int(value, variable_name)


@dataclass(frozen=True, slots=True)
class DatabaseSettings:
    url: str


@dataclass(frozen=True, slots=True)
class RuntimeSettings:
    project_name: str
    timezone: str
    reading_points: int
    late_reading_points: int


@dataclass(frozen=True, slots=True)
class TelegramSettings:
    bot_token: str
    admin_ids: tuple[int, ...]
    daily_post_chat_id: int
    discussion_chat_id: int
    resources_chat_id: int
    leaderboard_chat_id: int


@dataclass(frozen=True, slots=True)
class SchedulerSettings:
    daily_winners_hour: int
    daily_winners_minute: int
    weekly_winners_weekday: int
    weekly_winners_hour: int
    weekly_winners_minute: int
    monthly_winners_hour: int
    monthly_winners_minute: int


@dataclass(frozen=True, slots=True)
class Settings:
    database: DatabaseSettings
    runtime: RuntimeSettings
    telegram: TelegramSettings
    scheduler: SchedulerSettings

    # Backward-compatible properties. New code should prefer grouped settings.
    @property
    def project_name(self) -> str:
        return self.runtime.project_name

    @property
    def bot_token(self) -> str:
        return self.telegram.bot_token

    @property
    def database_url(self) -> str:
        return self.database.url

    @property
    def timezone(self) -> str:
        return self.runtime.timezone

    @property
    def reading_points(self) -> int:
        return self.runtime.reading_points

    @property
    def late_reading_points(self) -> int:
        return self.runtime.late_reading_points

    @property
    def admin_ids(self) -> tuple[int, ...]:
        return self.telegram.admin_ids

    @property
    def daily_post_chat_id(self) -> int:
        return self.telegram.daily_post_chat_id

    @property
    def discussion_chat_id(self) -> int:
        return self.telegram.discussion_chat_id

    @property
    def resources_chat_id(self) -> int:
        return self.telegram.resources_chat_id

    @property
    def leaderboard_chat_id(self) -> int:
        return self.telegram.leaderboard_chat_id

    @property
    def daily_winners_hour(self) -> int:
        return self.scheduler.daily_winners_hour

    @property
    def daily_winners_minute(self) -> int:
        return self.scheduler.daily_winners_minute

    @property
    def weekly_winners_weekday(self) -> int:
        return self.scheduler.weekly_winners_weekday

    @property
    def weekly_winners_hour(self) -> int:
        return self.scheduler.weekly_winners_hour

    @property
    def weekly_winners_minute(self) -> int:
        return self.scheduler.weekly_winners_minute

    @property
    def monthly_winners_hour(self) -> int:
        return self.scheduler.monthly_winners_hour

    @property
    def monthly_winners_minute(self) -> int:
        return self.scheduler.monthly_winners_minute


def get_database_settings() -> DatabaseSettings:
    ensure_runtime_directories()
    return DatabaseSettings(
        url=os.getenv(
            "DATABASE_URL",
            f"sqlite+aiosqlite:///{DATABASE_PATH.as_posix()}",
        ).strip()
    )


def get_runtime_settings() -> RuntimeSettings:
    return RuntimeSettings(
        project_name=os.getenv("PROJECT_NAME", "Algeria Reads").strip() or "Algeria Reads",
        timezone=os.getenv("TIMEZONE", "Africa/Algiers").strip() or "Africa/Algiers",
        reading_points=_parse_int(os.getenv("READING_POINTS", "10"), "READING_POINTS", minimum=0),
        late_reading_points=_parse_int(os.getenv("LATE_READING_POINTS", "5"), "LATE_READING_POINTS", minimum=0),
    )


def get_telegram_settings() -> TelegramSettings:
    bot_token = os.getenv("BOT_TOKEN", "").strip()
    if not bot_token:
        raise RuntimeError("BOT_TOKEN غير موجود داخل ملف .env")

    discussion_chat_id = parse_chat_id(os.getenv("DISCUSSION_CHAT_ID", ""), "DISCUSSION_CHAT_ID")
    return TelegramSettings(
        bot_token=bot_token,
        admin_ids=parse_admin_ids(os.getenv("ADMIN_IDS", "")),
        daily_post_chat_id=parse_chat_id(os.getenv("DAILY_POST_CHAT_ID", ""), "DAILY_POST_CHAT_ID"),
        discussion_chat_id=discussion_chat_id,
        resources_chat_id=parse_chat_id(os.getenv("RESOURCES_CHAT_ID", ""), "RESOURCES_CHAT_ID"),
        leaderboard_chat_id=parse_chat_id(
            os.getenv("LEADERBOARD_CHAT_ID", str(discussion_chat_id)),
            "LEADERBOARD_CHAT_ID",
        ),
    )


def get_scheduler_settings() -> SchedulerSettings:
    return SchedulerSettings(
        daily_winners_hour=_parse_int(os.getenv("DAILY_WINNERS_HOUR", "0"), "DAILY_WINNERS_HOUR", minimum=0, maximum=23),
        daily_winners_minute=_parse_int(os.getenv("DAILY_WINNERS_MINUTE", "5"), "DAILY_WINNERS_MINUTE", minimum=0, maximum=59),
        weekly_winners_weekday=_parse_int(os.getenv("WEEKLY_WINNERS_WEEKDAY", "4"), "WEEKLY_WINNERS_WEEKDAY", minimum=0, maximum=6),
        weekly_winners_hour=_parse_int(os.getenv("WEEKLY_WINNERS_HOUR", "0"), "WEEKLY_WINNERS_HOUR", minimum=0, maximum=23),
        weekly_winners_minute=_parse_int(os.getenv("WEEKLY_WINNERS_MINUTE", "10"), "WEEKLY_WINNERS_MINUTE", minimum=0, maximum=59),
        monthly_winners_hour=_parse_int(os.getenv("MONTHLY_WINNERS_HOUR", "0"), "MONTHLY_WINNERS_HOUR", minimum=0, maximum=23),
        monthly_winners_minute=_parse_int(os.getenv("MONTHLY_WINNERS_MINUTE", "15"), "MONTHLY_WINNERS_MINUTE", minimum=0, maximum=59),
    )


def get_settings() -> Settings:
    return Settings(
        database=get_database_settings(),
        runtime=get_runtime_settings(),
        telegram=get_telegram_settings(),
        scheduler=get_scheduler_settings(),
    )


database_settings = get_database_settings()
runtime_settings = get_runtime_settings()


class _SettingsProxy:
    """Load Telegram-sensitive settings only when an attribute is used."""

    _value: Settings | None = None

    def _load(self) -> Settings:
        if self._value is None:
            self._value = get_settings()
        return self._value

    def reload(self) -> Settings:
        self._value = get_settings()
        return self._value

    def __getattr__(self, name: str):
        return getattr(self._load(), name)


settings = _SettingsProxy()
