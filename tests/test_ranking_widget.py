from app.dashboard.models import DashboardSnapshot, DashboardStatus, ReaderSummary
from app.ui.widgets import RankingWidget


def make_snapshot(rank):
    return DashboardSnapshot(
        reader=ReaderSummary(
            full_name="Jean أمين",
            current_streak=2,
            display_title="قارئ",
            level=2,
            total_xp=30,
            weekly_rank=rank,
        ),
        status=DashboardStatus.NO_CHALLENGE,
        challenge=None,
        reading=None,
        day_number=0,
        total_days=0,
        completed_days=0,
        missing_days_count=0,
        seconds_remaining=60,
    )


def test_ranking_widget_for_unranked_reader():
    text = "\n".join(RankingWidget().render(make_snapshot(None)))
    assert "لم تدخل التصنيف" in text


def test_ranking_widget_uses_medal_for_top_three():
    text = "\n".join(RankingWidget().render(make_snapshot(2)))
    assert "🥈" in text
    assert "المركز الثاني" in text


def test_ranking_widget_uses_position_marker_after_top_three():
    text = "\n".join(RankingWidget().render(make_snapshot(7)))
    assert "📍" in text
    assert "#7" in text
