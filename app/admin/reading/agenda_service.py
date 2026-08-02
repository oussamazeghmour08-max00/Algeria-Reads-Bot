from __future__ import annotations

import csv
import io
from datetime import date

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.challenge import Challenge
from app.models.reading_agenda import ReadingAgendaDay


class AgendaService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_for_date(self, challenge: Challenge, reading_date: date) -> ReadingAgendaDay | None:
        day_number = (reading_date - challenge.start_date).days + 1
        if day_number < 1:
            return None
        result = await self.session.execute(select(ReadingAgendaDay).where(
            ReadingAgendaDay.challenge_id == challenge.id,
            ReadingAgendaDay.day_number == day_number,
        ))
        return result.scalar_one_or_none()

    async def total_days(self, challenge_id: int) -> int:
        value = await self.session.scalar(select(func.count(ReadingAgendaDay.id)).where(ReadingAgendaDay.challenge_id == challenge_id))
        return int(value or 0)

    async def list_days(self, challenge_id: int) -> list[ReadingAgendaDay]:
        result = await self.session.execute(select(ReadingAgendaDay).where(ReadingAgendaDay.challenge_id == challenge_id).order_by(ReadingAgendaDay.day_number))
        return list(result.scalars().all())

    async def clear(self, challenge_id: int) -> None:
        await self.session.execute(delete(ReadingAgendaDay).where(ReadingAgendaDay.challenge_id == challenge_id))
        await self.session.commit()

    async def replace_from_csv(self, challenge_id: int, raw: bytes) -> int:
        text = None
        for encoding in ("utf-8-sig", "utf-8", "cp1256"):
            try:
                text = raw.decode(encoding)
                break
            except UnicodeDecodeError:
                continue
        if text is None:
            raise ValueError("تعذر قراءة ترميز ملف CSV.")
        reader = csv.DictReader(io.StringIO(text))
        if not reader.fieldnames:
            raise ValueError("ملف CSV فارغ أو لا يحتوي على عناوين أعمدة.")

        aliases = {
            "day_number": ["day_number", "day", "اليوم", "رقم اليوم"],
            "pages_from": ["pages_from", "from_page", "من", "من صفحة"],
            "pages_to": ["pages_to", "to_page", "إلى", "الى", "إلى صفحة"],
            "start_title": ["start_title", "start", "بداية القراءة", "من العنوان"],
            "end_title": ["end_title", "end", "نهاية القراءة", "إلى العنوان"],
            "estimated_minutes": ["estimated_minutes", "minutes", "المدة", "الدقائق"],
            "quote": ["quote", "اقتباس", "اقتباس اليوم"],
            "agenda_url": ["agenda_url", "url", "رابط الأجندة", "الرابط"],
        }
        normalized = {name.strip().lower(): name for name in reader.fieldnames}
        def source(field: str):
            for alias in aliases[field]:
                if alias.lower() in normalized:
                    return normalized[alias.lower()]
            return None
        day_key = source("day_number")
        if day_key is None:
            raise ValueError("يجب أن يحتوي الملف على عمود day_number أو اليوم.")

        rows = []
        for index, row in enumerate(reader, start=2):
            try:
                day_number = int((row.get(day_key) or "").strip())
                if day_number <= 0:
                    raise ValueError
            except ValueError as exc:
                raise ValueError(f"رقم اليوم غير صالح في السطر {index}.") from exc
            values = {"challenge_id": challenge_id, "day_number": day_number}
            for field in ("pages_from", "pages_to", "estimated_minutes"):
                key = source(field)
                raw_value = (row.get(key) or "").strip() if key else ""
                values[field] = int(raw_value) if raw_value else None
            for field in ("start_title", "end_title", "quote", "agenda_url"):
                key = source(field)
                value = (row.get(key) or "").strip() if key else ""
                values[field] = value or None
            rows.append(ReadingAgendaDay(**values))
        if not rows:
            raise ValueError("لا توجد أيام قابلة للاستيراد في الملف.")
        if len({r.day_number for r in rows}) != len(rows):
            raise ValueError("يوجد رقم يوم مكرر في ملف الأجندة.")
        await self.session.execute(delete(ReadingAgendaDay).where(ReadingAgendaDay.challenge_id == challenge_id))
        self.session.add_all(rows)
        await self.session.commit()
        return len(rows)
