from __future__ import annotations

import importlib
import platform
import sys
import time
from dataclasses import dataclass
from pathlib import Path

from sqlalchemy import inspect, text

from app.admin.services.settings_service import DEFAULT_SETTINGS, SettingsService
from app.core.paths import BACKUPS_DIR, DATA_DIR, LOGS_DIR, TEMP_DIR, ensure_runtime_directories
from app.database.session import AsyncSessionLocal, engine


@dataclass(slots=True)
class SmokeResult:
    name: str
    ok: bool
    detail: str

    @property
    def icon(self) -> str:
        return "✅" if self.ok else "❌"


@dataclass(slots=True)
class SmokeReport:
    results: list[SmokeResult]
    elapsed_ms: int

    @property
    def passed(self) -> int:
        return sum(item.ok for item in self.results)

    @property
    def failed(self) -> int:
        return len(self.results) - self.passed


class SmokeTestService:
    REQUIRED_MODULES = (
        "aiogram",
        "sqlalchemy",
        "aiosqlite",
        "dotenv",
        "alembic",
    )

    REQUIRED_TABLES = {
        "users", "challenges", "daily_posts", "reading_logs",
        "bot_settings", "admins", "admin_permissions", "admin_audit_logs",
    }

    async def run(self) -> SmokeReport:
        started = time.perf_counter()
        results: list[SmokeResult] = []
        results.extend(self._check_python_and_platform())
        results.extend(self._check_imports())
        results.extend(self._check_directories())
        results.append(await self._check_database())
        results.append(await self._check_settings())
        elapsed = int((time.perf_counter() - started) * 1000)
        return SmokeReport(results, elapsed)

    def _check_python_and_platform(self) -> list[SmokeResult]:
        version_ok = sys.version_info >= (3, 11)
        return [
            SmokeResult("إصدار Python", version_ok, platform.python_version()),
            SmokeResult("نظام التشغيل", True, f"{platform.system()} {platform.release()}"),
        ]

    def _check_imports(self) -> list[SmokeResult]:
        output: list[SmokeResult] = []
        for module_name in self.REQUIRED_MODULES:
            try:
                importlib.import_module(module_name)
                output.append(SmokeResult(f"المكتبة {module_name}", True, "متوفرة"))
            except ImportError as error:
                output.append(SmokeResult(f"المكتبة {module_name}", False, str(error)))
        return output

    def _check_directories(self) -> list[SmokeResult]:
        ensure_runtime_directories()
        output: list[SmokeResult] = []
        for directory in (DATA_DIR, LOGS_DIR, BACKUPS_DIR, TEMP_DIR):
            writable = directory.exists() and directory.is_dir()
            probe = directory / ".write_test"
            if writable:
                try:
                    probe.write_text("ok", encoding="utf-8")
                    probe.unlink(missing_ok=True)
                except OSError:
                    writable = False
            output.append(SmokeResult(f"المجلد {directory.name}", writable, str(directory)))
        return output

    async def _check_database(self) -> SmokeResult:
        try:
            async with engine.connect() as connection:
                await connection.execute(text("SELECT 1"))
                tables = set(await connection.run_sync(lambda conn: inspect(conn).get_table_names()))
            missing = sorted(self.REQUIRED_TABLES - tables)
            if missing:
                return SmokeResult("قاعدة البيانات", False, f"جداول ناقصة: {', '.join(missing)}")
            return SmokeResult("قاعدة البيانات", True, f"{len(tables)} جدولًا متاحًا")
        except Exception as error:  # Report diagnostics instead of crashing the smoke test.
            return SmokeResult("قاعدة البيانات", False, f"{type(error).__name__}: {error}")

    async def _check_settings(self) -> SmokeResult:
        expected = {item["key"] for item in DEFAULT_SETTINGS}
        try:
            async with AsyncSessionLocal() as session:
                service = SettingsService(session)
                existing = {item.key for item in await service.list_all()}
            missing = sorted(expected - existing)
            if missing:
                return SmokeResult("الإعدادات", False, f"إعدادات ناقصة: {', '.join(missing)}")
            return SmokeResult("الإعدادات", True, f"{len(expected)} إعدادًا أساسيًا")
        except Exception as error:
            return SmokeResult("الإعدادات", False, f"{type(error).__name__}: {error}")


def render_smoke_report(report: SmokeReport) -> str:
    lines = [
        "🧪 <b>اختبارات الاستقرار السريعة</b>",
        "━━━━━━━━━━━━━━━━━━",
        "",
        f"النتيجة: <b>{report.passed} ناجح / {report.failed} فاشل</b>",
        f"المدة: <b>{report.elapsed_ms} ms</b>",
        "",
    ]
    for item in report.results:
        lines.append(f"{item.icon} <b>{item.name}</b>: {item.detail}")
    return "\n".join(lines)
