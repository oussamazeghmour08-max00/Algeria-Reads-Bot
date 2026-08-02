from __future__ import annotations

from html import escape

from app.dashboard.models import DashboardSnapshot
from app.ui.text import isolate_bidi


class ProfileWidget:
    """Render a compact reader identity card at the end of the dashboard."""

    def render(self, snapshot: DashboardSnapshot) -> list[str]:
        reader = snapshot.reader
        safe_name = escape(isolate_bidi(reader.full_name), quote=False)
        title = escape(reader.display_title or "قارئ", quote=False)
        return [
            f"👤 <b>{safe_name}</b>",
            f"🏅 {title}",
            f"⭐ المستوى <b>{max(reader.level, 1)}</b>  •  ✨ {max(reader.total_xp, 0)} XP",
        ]
