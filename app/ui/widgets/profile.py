from __future__ import annotations

from html import escape

from app.dashboard.models import DashboardSnapshot
from app.ui.text import isolate_bidi


class ProfileWidget:
    """Render the compact reader identity and progress summary."""

    def render(self, snapshot: DashboardSnapshot) -> list[str]:
        reader = snapshot.reader
        safe_name = escape(isolate_bidi(reader.full_name), quote=False)
        title = escape(reader.display_title or "قارئ", quote=False)
        return [
            "👤 <b>ملخص القارئ</b>",
            f"الاسم: <b>{safe_name}</b>",
            f"🏅 الرتبة: {title}",
            f"⭐ المستوى <b>{max(reader.level, 1)}</b> • <b>{max(reader.total_xp, 0)} XP</b>",
        ]
