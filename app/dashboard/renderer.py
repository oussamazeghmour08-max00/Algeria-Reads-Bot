from __future__ import annotations

import logging
from html import escape
from time import perf_counter

from app.dashboard.models import DashboardSnapshot
from app.ui.components import format_duration, progress_bar
from app.ui.text import isolate_bidi
from app.ui.widgets import ProfileWidget, ProgressWidget, ReadingWidget

logger = logging.getLogger(__name__)


class DashboardRenderer:
    """Compose the user home dashboard from reusable widgets."""

    @staticmethod
    def render(snapshot: DashboardSnapshot, *, created: bool = False) -> str:
        """Render one dashboard snapshot as Telegram HTML."""
        started_at = perf_counter()
        reader = snapshot.reader
        rank = f"#{reader.weekly_rank}" if reader.weekly_rank is not None else "غير مصنف"
        greeting = "أهلًا بك في رحلتك القرائية" if created else "مرحبًا بعودتك"
        safe_name = escape(isolate_bidi(reader.full_name), quote=False)

        lines = [
            "🇩🇿 <b>الجزائر تقرأ</b>",
            "━━━━━━━━━━━━━━━━━━",
            f"{greeting} يا <b>{safe_name}</b> 👋",
            "",
        ]

        lines.extend(ReadingWidget().render(snapshot))

        progress_lines = ProgressWidget().render(snapshot)
        if progress_lines:
            lines.extend(["", *progress_lines])

        lines.extend(
            [
                "",
                *ProfileWidget().render(snapshot),
                f"🔥 السلسلة: <b>{max(reader.current_streak, 0)}</b> يومًا",
                f"🏆 ترتيب الأسبوع: <b>{rank}</b>",
                "",
                "⏱ <b>الوقت حتى يوم القراءة التالي</b>",
                f"<code>{format_duration(snapshot.seconds_remaining)}</code>",
                "━━━━━━━━━━━━━━━━━━",
                "اختر القسم الذي تريد فتحه:",
            ]
        )
        result = "\n".join(lines)
        logger.debug(
            "Dashboard rendered in %.2f ms (status=%s, chars=%d)",
            (perf_counter() - started_at) * 1000,
            snapshot.status,
            len(result),
        )
        return result


def render_dashboard(snapshot: DashboardSnapshot, *, created: bool = False) -> str:
    """Backward-compatible functional dashboard rendering entry point."""
    return DashboardRenderer.render(snapshot, created=created)


__all__ = ["DashboardRenderer", "format_duration", "progress_bar", "render_dashboard"]
