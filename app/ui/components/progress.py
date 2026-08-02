from __future__ import annotations


def progress_bar(current: int, target: int, slots: int = 10) -> str:
    """Render a bounded text progress bar reusable across Telegram views."""
    if slots <= 0:
        return ""
    if target <= 0:
        return "░" * slots
    ratio = min(max(current / target, 0.0), 1.0)
    filled = round(ratio * slots)
    return "█" * filled + "░" * (slots - filled)
