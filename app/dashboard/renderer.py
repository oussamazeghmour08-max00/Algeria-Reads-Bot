from __future__ import annotations

import logging
from time import perf_counter

from app.dashboard.models import DashboardSnapshot
from app.ui.components import format_duration, progress_bar
from app.ui.widgets import (
    CountdownWidget,
    HeroWidget,
    ProfileWidget,
    ProgressWidget,
    RankingWidget,
    ReadingWidget,
    SmartCardWidget,
    StreakWidget,
    WidgetRegistry,
)

logger = logging.getLogger(__name__)


class DashboardRenderer:
    """Compose the user home dashboard from reusable widgets."""

    _registry = WidgetRegistry(
        [
            HeroWidget(),
            ReadingWidget(),
            CountdownWidget(),
            SmartCardWidget(),
            ProgressWidget(),
            StreakWidget(),
            RankingWidget(),
            ProfileWidget(),
        ]
    )

    @staticmethod
    def render(snapshot: DashboardSnapshot, *, created: bool = False) -> str:
        """Render one compact dashboard snapshot as Telegram HTML."""
        started_at = perf_counter()
        sections = DashboardRenderer._registry.render_sections(snapshot)

        lines: list[str] = []
        for index, section in enumerate(sections):
            if index:
                lines.append("")
            if index == 4:
                lines.extend(["━━━━━━━━━━━━━━━━━━", ""])
            lines.extend(section)

        lines.extend(
            [
                "",
                "━━━━━━━━━━━━━━━━━━",
                "⚡ <b>الإجراءات</b>",
                "ما الذي تريد فعله الآن؟",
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
