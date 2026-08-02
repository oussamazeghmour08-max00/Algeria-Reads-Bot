from __future__ import annotations

from html import escape

from app.dashboard.models import DashboardSnapshot, DashboardStatus
from app.ui.components import progress_bar
from app.ui.text import isolate_bidi


class HeroWidget:
    """Render the dashboard identity and current challenge at a glance."""

    def render(self, snapshot: DashboardSnapshot) -> list[str]:
        reader_name = escape(isolate_bidi(snapshot.reader.full_name), quote=False)
        lines = [
            "🇩🇿 <b>الجزائر تقرأ</b>",
            "━━━━━━━━━━━━━━━━━━",
            f"👤 <b>{reader_name}</b>",
            "مرحبًا بك 👋",
        ]

        if snapshot.status == DashboardStatus.NO_CHALLENGE or snapshot.challenge is None:
            lines.extend(["", "📚 لا يوجد تحدٍ نشط حاليًا."])
            return lines

        challenge_title = escape(snapshot.challenge.title, quote=False)
        lines.extend(
            [
                "",
                f"📚 <b>{challenge_title}</b>",
                f"📅 اليوم <b>{snapshot.day_number}</b> / <b>{snapshot.total_days}</b>",
                f"📊 التقدم: <b>{snapshot.challenge_progress_percent}%</b>",
                f"<code>{progress_bar(snapshot.day_number, snapshot.total_days, slots=16)}</code>",
            ]
        )
        return lines
