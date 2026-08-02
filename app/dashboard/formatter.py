from __future__ import annotations

from app.ui.components import format_duration, progress_bar


def format_pages(pages_from: int | None, pages_to: int | None) -> str:
    if pages_from is not None and pages_to is not None:
        return f"{pages_from} ← {pages_to}"
    if pages_from is not None:
        return f"ابتداءً من الصفحة {pages_from}"
    if pages_to is not None:
        return f"حتى الصفحة {pages_to}"
    return "راجع تفاصيل قراءة اليوم"


__all__ = ["format_duration", "format_pages", "progress_bar"]
