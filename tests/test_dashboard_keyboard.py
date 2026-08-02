import pytest

pytest.importorskip("aiogram")

from app.dashboard.keyboards import dashboard_keyboard
from app.dashboard.models import (
    ChallengeSummary,
    DashboardSnapshot,
    DashboardStatus,
    ReaderSummary,
    ReadingSummary,
)


def snapshot(status: DashboardStatus) -> DashboardSnapshot:
    return DashboardSnapshot(
        reader=ReaderSummary(
            full_name="قارئ",
            current_streak=0,
            display_title="قارئ",
            level=1,
            total_xp=0,
            weekly_rank=None,
        ),
        status=status,
        challenge=ChallengeSummary(id=1, title="تحدي"),
        reading=(
            ReadingSummary(id=12, title="قراءة", pages_from=None, pages_to=None, xp_reward=10)
            if status in {DashboardStatus.AVAILABLE, DashboardStatus.COMPLETED}
            else None
        ),
        day_number=1,
        total_days=30,
        completed_days=0,
        missing_days_count=2,
        seconds_remaining=10,
    )


def flatten(markup):
    return [button for row in markup.inline_keyboard for button in row]


def test_available_dashboard_has_complete_button():
    buttons = flatten(dashboard_keyboard(snapshot(DashboardStatus.AVAILABLE)))
    assert any(button.callback_data == "user:reading:complete:12" for button in buttons)
    assert any(button.callback_data == "user:missing:list" for button in buttons)


def test_completed_dashboard_has_completed_state():
    buttons = flatten(dashboard_keyboard(snapshot(DashboardStatus.COMPLETED)))
    assert any(button.callback_data == "user:reading:completed" for button in buttons)
