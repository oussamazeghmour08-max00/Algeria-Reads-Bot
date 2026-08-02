from __future__ import annotations

from app.dashboard.models import DashboardSnapshot, DashboardStatus


class StreakWidget:
    """Render streak information with minimal visual weight."""

    def render(self, snapshot: DashboardSnapshot) -> list[str]:
        current = max(int(snapshot.reader.current_streak), 0)
        best = max(int(snapshot.reader.best_streak), current, 0)

        if current <= 0:
            return [
                "🔥 <b>السلسلة الحالية: لم تبدأ بعد</b>",
                f"🏅 أفضل سلسلة: <b>{best}</b> يومًا",
            ]

        lines = [
            f"🔥 السلسلة الحالية: <b>{current}</b> يومًا",
            f"🏅 أفضل سلسلة: <b>{best}</b> يومًا",
        ]
        if snapshot.status == DashboardStatus.AVAILABLE:
            lines.append("⚠️ أكمل قراءة اليوم للحفاظ عليها.")
        elif snapshot.status == DashboardStatus.COMPLETED:
            lines.append("✅ قراءة اليوم موثقة، وسلسلتك محفوظة.")
        return lines
