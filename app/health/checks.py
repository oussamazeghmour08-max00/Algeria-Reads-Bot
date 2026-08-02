from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from time import perf_counter

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from app.core.paths import DATA_DIR, LOGS_DIR
from app.utils.time import get_now


@dataclass(frozen=True, slots=True)
class HealthCheckResult:
    name: str
    ok: bool
    detail: str
    duration_ms: int = 0


async def _check_database(engine: AsyncEngine) -> HealthCheckResult:
    started = perf_counter()
    try:
        async with engine.connect() as connection:
            value = await connection.scalar(text("SELECT 1"))
        ok = value == 1
        detail = "الاتصال بقاعدة البيانات ناجح" if ok else f"نتيجة غير متوقعة: {value!r}"
    except Exception as error:  # health checks must report, not crash
        ok = False
        detail = f"فشل الاتصال: {type(error).__name__}: {error}"
    return HealthCheckResult(
        name="database",
        ok=ok,
        detail=detail,
        duration_ms=int((perf_counter() - started) * 1000),
    )


def _check_directory(name: str, path: Path) -> HealthCheckResult:
    try:
        path.mkdir(parents=True, exist_ok=True)
        probe = path / ".healthcheck"
        probe.write_text(datetime.utcnow().isoformat(), encoding="utf-8")
        probe.unlink(missing_ok=True)
        return HealthCheckResult(name=name, ok=True, detail=str(path))
    except OSError as error:
        return HealthCheckResult(name=name, ok=False, detail=str(error))


def _check_time() -> HealthCheckResult:
    try:
        now = get_now()
        return HealthCheckResult(
            name="timezone",
            ok=now.tzinfo is not None,
            detail=f"{now.tzinfo}: {now.isoformat()}",
        )
    except Exception as error:
        return HealthCheckResult(name="timezone", ok=False, detail=str(error))


async def run_health_checks(engine: AsyncEngine) -> list[HealthCheckResult]:
    return [
        await _check_database(engine),
        _check_directory("data_directory", DATA_DIR),
        _check_directory("logs_directory", LOGS_DIR),
        _check_time(),
    ]
