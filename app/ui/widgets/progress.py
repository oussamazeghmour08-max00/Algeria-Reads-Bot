from __future__ import annotations

from app.dashboard.models import DashboardSnapshot
from app.ui.components import progress_bar


class ProgressWidget:
    """Render personal challenge completion without recalculating service data."""

    def render(self, snapshot: DashboardSnapshot) -> list[str]:
        if snapshot.challenge is None or snapshot.total_days <= 0:
            return []

        completed = min(max(snapshot.completed_days, 0), snapshot.total_days)
        remaining = max(snapshot.total_days - completed, 0)
        lines = [
            "📈 <b>تقدمك في التحدي</b>",
            f"<code>{progress_bar(completed, snapshot.total_days)}</code> "
            f"<b>{snapshot.reader_progress_percent}%</b>",
            f"✅ المكتمل: <b>{completed}</b> • ⏳ المتبقي: <b>{remaining}</b>",
        ]
        if snapshot.missing_days_count:
            lines.extend(
                [
                    "",
                    f"⚠️ لديك <b>{snapshot.missing_days_count}</b> يومًا سابقًا غير مكتمل.",
                ]
            )
        return lines
