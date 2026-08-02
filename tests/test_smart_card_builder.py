from app.dashboard.models import DashboardSnapshot, DashboardStatus, ReaderSummary
from app.dashboard.smart_card import build_smart_card


def make_snapshot(status: DashboardStatus, *, rank=None, streak=1, missing=0):
    return DashboardSnapshot(
        reader=ReaderSummary("قارئ", streak, "قارئ", 1, 0, rank),
        status=status,
        challenge=None,
        reading=None,
        day_number=1,
        total_days=10,
        completed_days=1,
        missing_days_count=missing,
        seconds_remaining=100,
    )


def test_smart_card_builder_prioritizes_top_three_completion():
    card = build_smart_card(make_snapshot(DashboardStatus.COMPLETED, rank=2))
    assert card.icon == "🏆"
    assert "أفضل 3" in card.title


def test_smart_card_builder_returns_actionable_unpublished_message():
    card = build_smart_card(make_snapshot(DashboardStatus.POST_NOT_PUBLISHED))
    assert "استعد" in card.title
    assert "إشعار" in (card.body or "")
