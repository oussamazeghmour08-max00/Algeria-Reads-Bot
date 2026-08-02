from __future__ import annotations

from app.dashboard.models import DashboardSnapshot
from app.ui.components import progress_bar


def _day_label(value: int) -> str:
    return "يوم" if value == 1 else "يومًا"


class ProgressWidget:
    """Render challenge progress in a concise dashboard card."""

    def render(self, snapshot: DashboardSnapshot) -> list[str]:
        if snapshot.challenge is None or snapshot.total_days <= 0:
            return []

        completed = min(max(snapshot.completed_days, 0), snapshot.total_days)
        remaining = max(snapshot.total_days - completed, 0)
        lines = [
            "📈 <b>تقدمك</b>",
            f"<code>{progress_bar(completed, snapshot.total_days, slots=16)}</code>",
            f"📊 <b>{snapshot.reader_progress_percent}%</b>",
            f"✅ أنجزت: <b>{completed}</b> {_day_label(completed)}",
            f"⏳ متبقٍ: <b>{remaining}</b> {_day_label(remaining)}",
        ]
        if snapshot.missing_days_count:
            lines.append(
                f"⚠️ <b>{snapshot.missing_days_count}</b> يومًا سابقًا غير مكتمل."
            )
        return lines
