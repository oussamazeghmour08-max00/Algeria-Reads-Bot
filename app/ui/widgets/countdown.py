from __future__ import annotations

from app.dashboard.models import DashboardSnapshot
from app.ui.components import format_duration


class CountdownWidget:
    """Render the reading-day countdown as a focused dashboard block."""

    def render(self, snapshot: DashboardSnapshot) -> list[str]:
        seconds = max(int(snapshot.seconds_remaining), 0)
        if seconds == 0:
            return [
                "⏳ <b>انتهى يوم القراءة</b>",
                "ستُحتسب القراءة التالية وفق سياسة التأخير.",
            ]
        return [
            "⏱ <b>حتى قراءة الغد</b>",
            f"<code>{format_duration(seconds)}</code>",
        ]
