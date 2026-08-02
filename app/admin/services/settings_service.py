from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.bot_setting import BotSetting


DEFAULT_SETTINGS: tuple[dict[str, Any], ...] = (
    {"key": "maintenance_mode", "value": "false", "value_type": "bool", "category": "system", "label": "وضع الصيانة", "description": "إيقاف وصول المستخدمين مؤقتًا مع إبقاء المشرفين.", "sort_order": 10},
    {"key": "reading_publish_time", "value": "20:00", "value_type": "time", "category": "reading", "label": "وقت نشر القراءة", "description": "وقت النشر اليومي بصيغة HH:MM.", "sort_order": 15},
    {"key": "reading_duration_minutes", "value": "60", "value_type": "int", "category": "reading", "label": "مدة القراءة", "description": "مدة جلسة القراءة بالدقائق.", "sort_order": 20},
    {"key": "extension_minutes", "value": "15", "value_type": "int", "category": "reading", "label": "مدة التمديد", "description": "عدد دقائق كل تمديد.", "sort_order": 30},
    {"key": "max_extensions", "value": "1", "value_type": "int", "category": "reading", "label": "الحد الأقصى للتمديد", "description": "عدد مرات التمديد المسموح بها.", "sort_order": 40},
    {"key": "reading_xp", "value": "10", "value_type": "int", "category": "points", "label": "نقاط إنهاء القراءة", "description": "XP الممنوحة عند إنهاء القراءة.", "sort_order": 50},
    {"key": "late_reading_xp", "value": "5", "value_type": "int", "category": "points", "label": "نقاط القراءة المتأخرة", "description": "XP الممنوحة عند الإنهاء المتأخر.", "sort_order": 60},
    {"key": "page_xp", "value": "1", "value_type": "int", "category": "points", "label": "نقاط كل صفحة", "description": "XP لكل صفحة مسجلة.", "sort_order": 65},
    {"key": "notifications_enabled", "value": "true", "value_type": "bool", "category": "notifications", "label": "الإشعارات العامة", "description": "تشغيل أو إيقاف الإشعارات العامة.", "sort_order": 70},
    {"key": "reading_reminders_enabled", "value": "true", "value_type": "bool", "category": "notifications", "label": "تذكيرات القراءة", "description": "تشغيل أو إيقاف تذكيرات القراءة.", "sort_order": 80},
)


class SettingsService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def seed_defaults(self) -> None:
        result = await self.session.execute(select(BotSetting.key))
        existing = set(result.scalars().all())
        for item in DEFAULT_SETTINGS:
            if item["key"] not in existing:
                self.session.add(BotSetting(**item))
        await self.session.commit()

    async def list_all(self) -> list[BotSetting]:
        result = await self.session.execute(
            select(BotSetting).order_by(BotSetting.category, BotSetting.sort_order, BotSetting.id)
        )
        return list(result.scalars().all())

    async def list_by_category(self, category: str) -> list[BotSetting]:
        result = await self.session.execute(
            select(BotSetting)
            .where(BotSetting.category == category)
            .order_by(BotSetting.sort_order, BotSetting.id)
        )
        return list(result.scalars().all())

    async def get_model(self, key: str) -> BotSetting | None:
        result = await self.session.execute(select(BotSetting).where(BotSetting.key == key))
        return result.scalar_one_or_none()

    async def get(self, key: str, default: Any = None) -> Any:
        setting = await self.get_model(key)
        if setting is None:
            return default
        return self._cast(setting.value, setting.value_type)

    async def set_value(self, key: str, value: Any) -> BotSetting:
        setting = await self.get_model(key)
        if setting is None:
            raise ValueError("الإعداد غير موجود.")
        if not setting.is_editable:
            raise ValueError("هذا الإعداد غير قابل للتعديل.")
        normalized = self.validate_and_normalize(value, setting.value_type)
        setting.value = normalized
        await self.session.commit()
        await self.session.refresh(setting)
        return setting

    async def toggle_bool(self, key: str) -> BotSetting:
        setting = await self.get_model(key)
        if setting is None or setting.value_type != "bool":
            raise ValueError("الإعداد غير موجود أو ليس من النوع المنطقي.")
        return await self.set_value(key, not self._cast(setting.value, "bool"))

    @staticmethod
    def validate_and_normalize(value: Any, value_type: str) -> str:
        text = str(value).strip()
        if value_type == "bool":
            lowered = text.lower()
            if lowered in {"1", "true", "yes", "on", "نعم", "تشغيل", "مفعل", "مفعّل"}:
                return "true"
            if lowered in {"0", "false", "no", "off", "لا", "إيقاف", "معطل", "معطّل"}:
                return "false"
            raise ValueError("أرسل نعم/لا أو true/false.")
        if value_type == "int":
            number = int(text)
            if number < 0:
                raise ValueError("القيمة يجب ألا تكون سالبة.")
            return str(number)
        if value_type == "float":
            return str(float(text))
        if value_type == "time":
            parts = text.split(":")
            if len(parts) != 2:
                raise ValueError("استخدم صيغة الوقت HH:MM مثل 20:00.")
            hour, minute = int(parts[0]), int(parts[1])
            if not 0 <= hour <= 23 or not 0 <= minute <= 59:
                raise ValueError("الوقت غير صالح.")
            return f"{hour:02d}:{minute:02d}"
        if not text:
            raise ValueError("لا يمكن أن تكون القيمة فارغة.")
        return text

    @staticmethod
    def _cast(value: str, value_type: str) -> Any:
        if value_type == "bool":
            return value.strip().lower() in {"1", "true", "yes", "on"}
        if value_type == "int":
            return int(value)
        if value_type == "float":
            return float(value)
        return value
