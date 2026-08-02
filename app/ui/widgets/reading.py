from __future__ import annotations

from html import escape

from app.dashboard.models import DashboardSnapshot, DashboardStatus, ReadingSummary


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
    """Render today's reading as the primary action card."""

    def render(self, snapshot: DashboardSnapshot) -> list[str]:
        if snapshot.status == DashboardStatus.NO_CHALLENGE:
            return []

        if snapshot.status == DashboardStatus.POST_NOT_PUBLISHED:
            return [
                "📖 <b>قراءة اليوم</b>",
                "🔔 <b>لم تُنشر بعد</b>",
                "سيتم إشعارك فور نشرها.",
            ]

        reading = snapshot.reading
        if reading is None:
            return ["📖 <b>تعذر تحميل قراءة اليوم</b>"]

        state = (
            "✅ تم إكمال قراءة اليوم"
            if snapshot.status == DashboardStatus.COMPLETED
            else "🎯 مهمتك الآن: أكمل قراءة اليوم"
        )
        return [
            f"📖 <b>{escape(reading.title or 'قراءة اليوم')}</b>",
            f"📄 <b>{format_pages(reading)}</b>  •  ✨ <b>+{max(int(reading.xp_reward), 0)} XP</b>",
            state,
        ]
