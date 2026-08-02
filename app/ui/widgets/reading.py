from __future__ import annotations

from html import escape

from app.dashboard.models import DashboardSnapshot, DashboardStatus, ReadingSummary
from app.ui.components import progress_bar


def format_pages(reading: ReadingSummary | object | None) -> str:
    """Format a reading page range for display."""
    if reading is None:
        return "غير متاحة بعد"

    pages_from = getattr(reading, "pages_from", None)
    pages_to = getattr(reading, "pages_to", None)

    if pages_from is not None and pages_to is not None:
        return f"{pages_from} ← {pages_to}"
    if pages_from is not None:
        return f"ابتداءً من الصفحة {pages_from}"
    if pages_to is not None:
        return f"حتى الصفحة {pages_to}"
    return "راجع تفاصيل قراءة اليوم"


class ReadingWidget:
    """Render the active challenge and today's reading section."""

    def render(self, snapshot: DashboardSnapshot) -> list[str]:
        if snapshot.status == DashboardStatus.NO_CHALLENGE:
            return [
                "📚 <b>التحدي الحالي</b>",
                "لا يوجد تحدٍ نشط في الوقت الحالي.",
                "سيتم إعلامك عند إطلاق التحدي القادم.",
            ]

        challenge = snapshot.challenge
        if challenge is None:
            return [
                "📚 <b>التحدي الحالي</b>",
                "تعذر تحميل بيانات التحدي الحالي.",
            ]

        lines = [
            "📚 <b>التحدي الحالي</b>",
            f"<b>{escape(challenge.title)}</b>",
            f"📅 اليوم <b>{snapshot.day_number}</b> من <b>{snapshot.total_days}</b>",
            f"<code>{progress_bar(snapshot.day_number, snapshot.total_days)}</code> "
            f"<b>{snapshot.challenge_progress_percent}%</b>",
            "",
        ]

        if snapshot.status == DashboardStatus.POST_NOT_PUBLISHED:
            lines.extend(
                [
                    "📖 <b>قراءة اليوم</b>",
                    "لم تُنشر قراءة اليوم بعد.",
                    "سيظهر محتواها هنا فور نشرها.",
                ]
            )
            return lines

        reading = snapshot.reading
        if reading is None:
            lines.extend(
                [
                    "📖 <b>قراءة اليوم</b>",
                    "تعذر تحميل بيانات قراءة اليوم.",
                ]
            )
            return lines

        status_text = (
            "✅ تم إكمال قراءة اليوم"
            if snapshot.status == DashboardStatus.COMPLETED
            else "⏳ لم تُكمل قراءة اليوم بعد"
        )
        lines.extend(
            [
                "📖 <b>قراءة اليوم</b>",
                f"📌 {escape(reading.title or 'قراءة اليوم')}",
                f"📄 الصفحات: <b>{format_pages(reading)}</b>",
                f"⭐ المكافأة: <b>{max(int(reading.xp_reward), 0)} XP</b>",
                status_text,
            ]
        )
        return lines
