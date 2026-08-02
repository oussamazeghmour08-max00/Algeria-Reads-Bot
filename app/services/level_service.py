from app.services.progress_service import JOURNEY_STAGES, LevelProgress, ProgressService


class LevelService:
    """Facade for level, title, and journey calculations."""

    @staticmethod
    def progress(total_xp: int) -> LevelProgress:
        return ProgressService.get_progress(total_xp)

    @staticmethod
    def journey(total_xp: int) -> list[str]:
        progress = ProgressService.get_progress(total_xp)
        return ProgressService.journey_lines(progress.level)

    @staticmethod
    def next_stage(total_xp: int):
        progress = ProgressService.get_progress(total_xp)
        for stage in JOURNEY_STAGES:
            if stage.min_level > progress.level:
                required_xp = ProgressService.xp_for_level(stage.min_level)
                return stage, max(required_xp - progress.total_xp, 0)
        return None, 0
