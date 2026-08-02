from __future__ import annotations

from dataclasses import dataclass
import os


def _as_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True, slots=True)
class FeatureFlags:
    dashboard_cache: bool = False
    community_center: bool = False
    notification_inbox: bool = False
    automation_engine: bool = False


def load_feature_flags() -> FeatureFlags:
    return FeatureFlags(
        dashboard_cache=_as_bool(os.getenv("FEATURE_DASHBOARD_CACHE")),
        community_center=_as_bool(os.getenv("FEATURE_COMMUNITY_CENTER")),
        notification_inbox=_as_bool(os.getenv("FEATURE_NOTIFICATION_INBOX")),
        automation_engine=_as_bool(os.getenv("FEATURE_AUTOMATION_ENGINE")),
    )
