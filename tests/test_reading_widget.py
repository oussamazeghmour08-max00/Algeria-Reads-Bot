from app.dashboard.models import (
    ChallengeSummary,
    DashboardSnapshot,
    DashboardStatus,
    ReaderSummary,
    ReadingSummary,
)
from app.ui.widgets.reading import ReadingWidget, format_pages


def make_reader() -> ReaderSummary:
    return ReaderSummary(
        full_name="قارئ",
        current_streak=1,
        display_title="قارئ",
        level=1,
        total_xp=10,
        weekly_rank=None,
    )


def make_snapshot(
    *,
    status: DashboardStatus,
    challenge: ChallengeSummary | None = None,
    reading: ReadingSummary | None = None,
) -> DashboardSnapshot:
    return DashboardSnapshot(
        reader=make_reader(),
        status=status,
        challenge=challenge,
        reading=reading,
        day_number=3,
        total_days=10,
        completed_days=2,
        missing_days_count=0,
        seconds_remaining=60,
    )


def test_format_pages_variants():
    assert format_pages(None) == "غير متاحة بعد"
    assert format_pages(ReadingSummary(1, "x", 5, 9, 10)) == "5 ← 9"
    assert format_pages(ReadingSummary(1, "x", 5, None, 10)) == "ابتداءً من الصفحة 5"
    assert format_pages(ReadingSummary(1, "x", None, 9, 10)) == "حتى الصفحة 9"


def test_reading_widget_without_challenge():
    lines = ReadingWidget().render(
        make_snapshot(status=DashboardStatus.NO_CHALLENGE)
    )
    assert "لا يوجد تحدٍ نشط" in "\n".join(lines)


def test_reading_widget_for_unpublished_post():
    lines = ReadingWidget().render(
        make_snapshot(
            status=DashboardStatus.POST_NOT_PUBLISHED,
            challenge=ChallengeSummary(id=1, title="تحدي تجريبي"),
        )
    )
    text = "\n".join(lines)
    assert "تحدي تجريبي" in text
    assert "لم تُنشر قراءة اليوم بعد" in text


def test_reading_widget_for_available_post_escapes_content():
    lines = ReadingWidget().render(
        make_snapshot(
            status=DashboardStatus.AVAILABLE,
            challenge=ChallengeSummary(id=1, title="تحدي <خاص>"),
            reading=ReadingSummary(
                id=2,
                title="قراءة <اليوم>",
                pages_from=10,
                pages_to=20,
                xp_reward=10,
            ),
        )
    )
    text = "\n".join(lines)
    assert "تحدي &lt;خاص&gt;" in text
    assert "قراءة &lt;اليوم&gt;" in text
    assert "10 ← 20" in text
    assert "لم تُكمل قراءة اليوم بعد" in text


def test_reading_widget_for_completed_post():
    lines = ReadingWidget().render(
        make_snapshot(
            status=DashboardStatus.COMPLETED,
            challenge=ChallengeSummary(id=1, title="التحدي"),
            reading=ReadingSummary(
                id=2,
                title="اليوم الثالث",
                pages_from=None,
                pages_to=None,
                xp_reward=-5,
            ),
        )
    )
    text = "\n".join(lines)
    assert "تم إكمال قراءة اليوم" in text
    assert "0 XP" in text
