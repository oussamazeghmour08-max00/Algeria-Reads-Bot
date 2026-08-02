from app.dashboard.models import ChallengeSummary, DashboardSnapshot, DashboardStatus, ReaderSummary
from app.dashboard.renderer import render_dashboard


def snapshot() -> DashboardSnapshot:
    return DashboardSnapshot(
        reader=ReaderSummary("Oussama Zeghmour", 1, "🌱 مستكشف", 2, 110, 2),
        status=DashboardStatus.POST_NOT_PUBLISHED,
        challenge=ChallengeSummary(1, "الأشياء الأولى أولًا"),
        reading=None,
        day_number=4,
        total_days=33,
        completed_days=1,
        missing_days_count=0,
        seconds_remaining=3661,
    )


def test_dashboard_polish_uses_group_separators_only():
    text = render_dashboard(snapshot())
    assert "⏱ <b>حتى قراءة الغد</b>" in text
    assert "Oussama Zeghmour" in text
    assert "┄" not in text
    assert text.count("━━━━━━━━━━━━━━━━━━") == 3


def test_dashboard_polish_places_smart_card_before_progress():
    text = render_dashboard(snapshot())
    assert text.index("استعد لقراءة اليوم") < text.index("📈 <b>تقدمك</b>")
