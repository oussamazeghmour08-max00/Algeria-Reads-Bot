from __future__ import annotations

from dataclasses import dataclass


MAX_LEVEL = 100


@dataclass(frozen=True, slots=True)
class LevelProgress:
    level: int
    title: str
    title_icon: str
    current_level_xp: int
    level_span_xp: int
    total_xp: int
    current_level_start_xp: int
    next_level_xp: int | None
    progress_percent: int
    remaining_xp: int

    @property
    def display_title(self) -> str:
        return f"{self.title_icon} {self.title}"


@dataclass(frozen=True, slots=True)
class JourneyStage:
    min_level: int
    max_level: int
    icon: str
    title: str


JOURNEY_STAGES: tuple[JourneyStage, ...] = (
    JourneyStage(1, 5, "🌱", "مستكشف"),
    JourneyStage(6, 10, "📖", "قارئ"),
    JourneyStage(11, 20, "📚", "باحث"),
    JourneyStage(21, 35, "🏅", "مثقف"),
    JourneyStage(36, 50, "⭐", "قدوة"),
    JourneyStage(51, 75, "👑", "سفير القراءة"),
    JourneyStage(76, MAX_LEVEL, "💎", "أسطورة الجزائر تقرأ"),
)


class ProgressService:
    """The single source of truth for levels, titles and reader progression."""

    @staticmethod
    def xp_for_level(level: int) -> int:
        """Return the total XP required to *reach* a level.

        The curve starts gently and becomes progressively harder:
        L1=0, L2=100, L3=250, L4=450, L5=700.
        """
        safe_level = min(max(int(level), 1), MAX_LEVEL)
        if safe_level == 1:
            return 0
        return 25 * (safe_level - 1) * (safe_level + 2)

    @classmethod
    def calculate_level(cls, total_xp: int) -> int:
        xp = max(int(total_xp), 0)
        low, high = 1, MAX_LEVEL
        while low < high:
            middle = (low + high + 1) // 2
            if cls.xp_for_level(middle) <= xp:
                low = middle
            else:
                high = middle - 1
        return low

    @staticmethod
    def stage_for_level(level: int) -> JourneyStage:
        safe_level = min(max(int(level), 1), MAX_LEVEL)
        for stage in JOURNEY_STAGES:
            if stage.min_level <= safe_level <= stage.max_level:
                return stage
        return JOURNEY_STAGES[-1]

    @classmethod
    def get_progress(cls, total_xp: int) -> LevelProgress:
        xp = max(int(total_xp), 0)
        level = cls.calculate_level(xp)
        stage = cls.stage_for_level(level)
        start_xp = cls.xp_for_level(level)

        if level >= MAX_LEVEL:
            return LevelProgress(
                level=level,
                title=stage.title,
                title_icon=stage.icon,
                current_level_xp=0,
                level_span_xp=0,
                total_xp=xp,
                current_level_start_xp=start_xp,
                next_level_xp=None,
                progress_percent=100,
                remaining_xp=0,
            )

        next_xp = cls.xp_for_level(level + 1)
        span = max(next_xp - start_xp, 1)
        current = min(max(xp - start_xp, 0), span)
        percent = min(max(round(current * 100 / span), 0), 100)
        return LevelProgress(
            level=level,
            title=stage.title,
            title_icon=stage.icon,
            current_level_xp=current,
            level_span_xp=span,
            total_xp=xp,
            current_level_start_xp=start_xp,
            next_level_xp=next_xp,
            progress_percent=percent,
            remaining_xp=max(next_xp - xp, 0),
        )

    @classmethod
    def journey_lines(cls, current_level: int) -> list[str]:
        safe_level = min(max(int(current_level), 1), MAX_LEVEL)
        lines: list[str] = []
        for stage in JOURNEY_STAGES:
            if stage.min_level <= safe_level <= stage.max_level:
                marker = "▶"
                status = f"المستوى {safe_level}"
            elif safe_level > stage.max_level:
                marker = "✅"
                status = "مكتملة"
            else:
                marker = "🔒"
                status = f"تفتح عند المستوى {stage.min_level}"
            lines.append(f"{marker} {stage.icon} <b>{stage.title}</b> — {status}")
        return lines
