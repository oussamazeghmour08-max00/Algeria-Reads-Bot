from __future__ import annotations

from collections.abc import Iterable

from app.dashboard.models import DashboardSnapshot
from app.ui.widgets.base import DashboardWidget


class WidgetRegistry:
    """Ordered collection that composes reusable dashboard widgets."""

    def __init__(self, widgets: Iterable[DashboardWidget] = ()) -> None:
        self._widgets = list(widgets)

    def register(self, widget: DashboardWidget) -> None:
        self._widgets.append(widget)

    def render_sections(self, snapshot: DashboardSnapshot) -> list[list[str]]:
        sections: list[list[str]] = []
        for widget in self._widgets:
            lines = widget.render(snapshot)
            if lines:
                sections.append(lines)
        return sections
