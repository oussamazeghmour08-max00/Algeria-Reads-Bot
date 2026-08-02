from __future__ import annotations

from app.dashboard.models import DashboardSnapshot


_TOP_POSITIONS = {
    1: ("🥇", "المركز الأول"),
    2: ("🥈", "المركز الثاني"),
    3: ("🥉", "المركز الثالث"),
}


class RankingWidget:
    """Render a compact weekly leaderboard position."""

    def render(self, snapshot: DashboardSnapshot) -> list[str]:
        rank = snapshot.reader.weekly_rank
        if rank is None or int(rank) <= 0:
            return [
                "🏆 <b>ترتيبك هذا الأسبوع</b>",
                "لم تدخل التصنيف بعد.",
            ]

        position = int(rank)
        if position in _TOP_POSITIONS:
            medal, label = _TOP_POSITIONS[position]
            position_line = f"{medal} <b>{label}</b>"
        else:
            position_line = f"📍 المركز: <b>#{position}</b>"
        return [
            "🏆 <b>ترتيبك هذا الأسبوع</b>",
            position_line,
        ]
