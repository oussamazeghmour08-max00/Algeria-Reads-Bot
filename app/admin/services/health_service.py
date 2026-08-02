from __future__ import annotations

import asyncio
import os
import platform
import shutil
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from aiogram import Bot
from aiogram.enums import ChatMemberStatus
from sqlalchemy import inspect, text

from app.admin.services.settings_service import DEFAULT_SETTINGS, SettingsService
from app.core.config import BASE_DIR, settings
from app.database.session import AsyncSessionLocal, engine


@dataclass(slots=True)
class HealthItem:
    key: str
    label: str
    status: str
    detail: str
    meta: dict[str, Any] = field(default_factory=dict)

    @property
    def icon(self) -> str:
        return {"ok": "🟢", "warning": "🟡", "error": "🔴"}.get(self.status, "⚪")


@dataclass(slots=True)
class HealthReport:
    items: list[HealthItem]
    checked_at: float
    total_ms: int

    @property
    def overall_status(self) -> str:
        statuses = {item.status for item in self.items}
        if "error" in statuses:
            return "توجد مشكلة تحتاج إلى تدخل"
        if "warning" in statuses:
            return "يعمل مع بعض التنبيهات"
        return "جميع الأنظمة تعمل بصورة جيدة"


class HealthService:
    REQUIRED_TABLES = {
        "users", "challenges", "daily_posts", "reading_logs",
        "bot_settings", "admins", "admin_permissions", "admin_audit_logs",
    }

    def __init__(self, bot: Bot) -> None:
        self.bot = bot

    async def run(self) -> HealthReport:
        started = time.perf_counter()
        checks = await asyncio.gather(
            self._check_bot(),
            self._check_database(),
            self._check_chat("reading_channel", "قناة القراءة", settings.daily_post_chat_id),
            self._check_chat("resources_channel", "قناة المصادر", settings.resources_chat_id),
            self._check_discussion(),
            self._check_settings(),
            self._check_scheduler(),
            self._check_storage(),
            self._check_memory(),
            return_exceptions=True,
        )
        items: list[HealthItem] = []
        for index, result in enumerate(checks):
            if isinstance(result, Exception):
                items.append(HealthItem(f"internal_{index}", "فحص داخلي", "error", str(result)[:180]))
            else:
                items.append(result)
        total_ms = int((time.perf_counter() - started) * 1000)
        return HealthReport(items=items, checked_at=time.time(), total_ms=total_ms)

    async def _check_bot(self) -> HealthItem:
        started = time.perf_counter()
        me = await self.bot.get_me()
        elapsed = int((time.perf_counter() - started) * 1000)
        return HealthItem("bot", "البوت", "ok", f"@{me.username or me.first_name} — الاستجابة {elapsed} ms", {"latency_ms": elapsed})

    async def _check_database(self) -> HealthItem:
        started = time.perf_counter()
        async with engine.connect() as connection:
            await connection.execute(text("SELECT 1"))
            tables = set(await connection.run_sync(lambda sync_conn: inspect(sync_conn).get_table_names()))
            missing = sorted(self.REQUIRED_TABLES - tables)
            migration = (await connection.execute(text("SELECT version_num FROM alembic_version LIMIT 1"))).scalar_one_or_none() if "alembic_version" in tables else None
        elapsed = int((time.perf_counter() - started) * 1000)
        if missing:
            return HealthItem("database", "قاعدة البيانات", "error", f"متصلة ({elapsed} ms)، جداول ناقصة: {', '.join(missing)}")
        suffix = f" — Migration: {migration}" if migration else " — لا يوجد رقم Migration"
        return HealthItem("database", "قاعدة البيانات", "ok", f"متصلة — {elapsed} ms — جميع الجداول الأساسية موجودة{suffix}", {"latency_ms": elapsed, "migration": migration})

    async def _check_chat(self, key: str, label: str, chat_id: int) -> HealthItem:
        chat = await self.bot.get_chat(chat_id)
        me = await self.bot.get_me()
        member = await self.bot.get_chat_member(chat_id, me.id)
        status = member.status
        is_admin = status in {ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.CREATOR}
        if not is_admin:
            return HealthItem(key, label, "error", f"متصلة باسم «{chat.title or chat.full_name}»، لكن البوت ليس مشرفًا")
        rights: list[str] = []
        for attr, title in (("can_post_messages", "النشر"), ("can_delete_messages", "الحذف"), ("can_pin_messages", "التثبيت"), ("can_manage_chat", "إدارة الدردشة")):
            if bool(getattr(member, attr, False)):
                rights.append(title)
        detail = f"متصلة — البوت مشرف — الصلاحيات: {', '.join(rights) if rights else 'صلاحيات محدودة'}"
        status_value = "ok" if rights else "warning"
        return HealthItem(key, label, status_value, detail, {"chat_id": chat_id, "rights": rights})

    async def _check_discussion(self) -> HealthItem:
        chat = await self.bot.get_chat(settings.discussion_chat_id)
        me = await self.bot.get_me()
        member = await self.bot.get_chat_member(settings.discussion_chat_id, me.id)
        is_admin = member.status in {ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.CREATOR}
        reading_chat = await self.bot.get_chat(settings.daily_post_chat_id)
        linked_id = getattr(reading_chat, "linked_chat_id", None)
        linked_ok = linked_id == settings.discussion_chat_id
        if not is_admin:
            return HealthItem("discussion", "مجموعة التعليقات", "error", f"متصلة باسم «{chat.title}»، لكن البوت ليس مشرفًا")
        if linked_id is not None and not linked_ok:
            return HealthItem("discussion", "مجموعة التعليقات", "warning", "البوت مشرف، لكن المجموعة لا تطابق المجموعة المرتبطة بقناة القراءة")
        link_text = "ومرتبطة بقناة القراءة" if linked_ok else "— تعذر تأكيد الربط من Telegram"
        return HealthItem("discussion", "مجموعة التعليقات", "ok" if linked_ok else "warning", f"متصلة — البوت مشرف {link_text}")

    async def _check_settings(self) -> HealthItem:
        defaults = {item["key"] for item in DEFAULT_SETTINGS}
        async with AsyncSessionLocal() as session:
            service = SettingsService(session)
            existing_before = {item.key for item in await service.list_all()}
            missing = sorted(defaults - existing_before)
            if missing:
                await service.seed_defaults()
        if missing:
            return HealthItem("settings", "إعدادات البوت", "warning", f"تمت استعادة {len(missing)} إعدادات افتراضية ناقصة: {', '.join(missing)}")
        return HealthItem("settings", "إعدادات البوت", "ok", f"مكتملة — {len(defaults)} إعدادات أساسية")

    async def _check_scheduler(self) -> HealthItem:
        scheduler_dir = Path(BASE_DIR) / "app" / "scheduler"
        python_files = [path for path in scheduler_dir.glob("*.py") if path.name != "__init__.py"] if scheduler_dir.exists() else []
        if not python_files:
            return HealthItem("scheduler", "المجدول", "warning", "لا يوجد Scheduler فعّال مسجل داخل المشروع حاليًا")
        return HealthItem("scheduler", "المجدول", "ok", f"ملفات المجدول موجودة: {', '.join(path.stem for path in python_files)}")

    async def _check_storage(self) -> HealthItem:
        usage = shutil.disk_usage(BASE_DIR)
        free_gb = usage.free / (1024 ** 3)
        used_percent = (usage.used / usage.total * 100) if usage.total else 0
        status = "error" if free_gb < 0.5 else "warning" if free_gb < 2 else "ok"
        db_path = Path(BASE_DIR) / "data" / "algeria_reads.db"
        db_mb = db_path.stat().st_size / (1024 ** 2) if db_path.exists() else 0
        return HealthItem("storage", "مساحة التخزين", status, f"المتاح {free_gb:.2f} GB — المستخدم {used_percent:.1f}% — قاعدة البيانات {db_mb:.2f} MB")

    async def _check_memory(self) -> HealthItem:
        memory_mb, source = _get_process_memory_mb()
        if memory_mb is None:
            return HealthItem(
                "memory",
                "استهلاك الذاكرة",
                "warning",
                "تعذر قياس استهلاك الذاكرة على هذا النظام",
            )
        status = "warning" if memory_mb > 500 else "ok"
        return HealthItem(
            "memory",
            "استهلاك الذاكرة",
            status,
            f"حوالي {memory_mb:.1f} MB — المصدر: {source}",
            {"memory_mb": round(memory_mb, 2), "source": source},
        )


def _get_process_memory_mb() -> tuple[float | None, str]:
    """Return current process RSS in MB using a cross-platform strategy.

    psutil is used when available. The standard-library fallbacks keep the
    health page functional on Windows, Linux and macOS without requiring an
    extra package.
    """
    try:
        import psutil  # type: ignore

        rss = psutil.Process(os.getpid()).memory_info().rss
        return rss / (1024 ** 2), "psutil"
    except (ImportError, OSError, RuntimeError):
        pass

    system = platform.system()

    if system == "Windows":
        try:
            import ctypes
            from ctypes import wintypes

            class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
                _fields_ = [
                    ("cb", wintypes.DWORD),
                    ("PageFaultCount", wintypes.DWORD),
                    ("PeakWorkingSetSize", ctypes.c_size_t),
                    ("WorkingSetSize", ctypes.c_size_t),
                    ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                    ("PagefileUsage", ctypes.c_size_t),
                    ("PeakPagefileUsage", ctypes.c_size_t),
                ]

            counters = PROCESS_MEMORY_COUNTERS()
            counters.cb = ctypes.sizeof(counters)
            process = ctypes.windll.kernel32.GetCurrentProcess()
            success = ctypes.windll.psapi.GetProcessMemoryInfo(
                process, ctypes.byref(counters), counters.cb
            )
            if success:
                return counters.WorkingSetSize / (1024 ** 2), "Windows API"
        except (AttributeError, OSError, ValueError):
            pass

    if system == "Linux":
        try:
            status_path = Path("/proc/self/status")
            for line in status_path.read_text(encoding="utf-8").splitlines():
                if line.startswith("VmRSS:"):
                    rss_kb = float(line.split()[1])
                    return rss_kb / 1024, "/proc/self/status"
        except (OSError, ValueError, IndexError):
            pass

    if system == "Darwin":
        try:
            import resource

            rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
            return rss / (1024 ** 2), "resource"
        except (ImportError, OSError, ValueError):
            pass

    return None, "unavailable"


def render_health_report(report: HealthReport) -> str:
    lines = [
        "🩺 <b>مركز مراقبة الجزائر تقرأ</b>",
        "━━━━━━━━━━━━━━━━━━",
        "",
        f"الحالة العامة: <b>{report.overall_status}</b>",
        f"مدة الفحص الكامل: <b>{report.total_ms} ms</b>",
        "",
    ]
    for item in report.items:
        lines.extend([f"{item.icon} <b>{item.label}</b>", item.detail, ""])
    lines.append("اضغط «فحص الآن» لتحديث التقرير.")
    return "\n".join(lines)
