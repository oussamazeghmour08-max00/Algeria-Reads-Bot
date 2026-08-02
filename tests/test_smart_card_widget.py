from app.dashboard.models import DashboardSnapshot, DashboardStatus, ReaderSummary
from app.ui.widgets.smart_card import SmartCardWidget


def make_snapshot(status: DashboardStatus, *, rank=None, streak=0, missing=0):
    return DashboardSnapshot(
        reader=ReaderSummary("قارئ", streak, "قارئ", 1, 0, rank),
        status=status,
        challenge=None,
        reading=None,
        day_number=0,
        total_days=0,
        completed_days=0,
        missing_days_count=missing,
        seconds_remaining=100,
    )


def test_smart_card_congratulates_top_three_after_completion():
    text = "\n".join(SmartCardWidget().render(make_snapshot(DashboardStatus.COMPLETED, rank=2)))
    assert "حالتك اليوم" in text
    assert "أفضل 3" in text


def test_smart_card_encourages_new_streak():
    text = "\n".join(SmartCardWidget().render(make_snapshot(DashboardStatus.AVAILABLE, streak=0)))
    assert "أول سلسلة" in text
