from __future__ import annotations

from typing import Protocol

from app.dashboard.models import DashboardSnapshot


class DashboardWidget(Protocol):
    """Contract for dashboard widgets that render snapshot sections."""

    def render(self, snapshot: DashboardSnapshot) -> list[str]:
        """Return the widget lines without joining the full dashboard message."""
        ...
