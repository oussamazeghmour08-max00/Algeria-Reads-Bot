import json
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.admin import AdminAuditLog


class AuditLogService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def record(self, *, actor_telegram_id: int, action: str, target_type: str | None = None, target_id: str | None = None, old_data: Any = None, new_data: Any = None, success: bool = True, error_message: str | None = None) -> None:
        self.session.add(AdminAuditLog(
            actor_telegram_id=actor_telegram_id,
            action=action,
            target_type=target_type,
            target_id=target_id,
            old_data=self._serialize(old_data),
            new_data=self._serialize(new_data),
            success=success,
            error_message=error_message,
        ))
        await self.session.commit()

    @staticmethod
    def _serialize(value: Any) -> str | None:
        if value is None:
            return None
        return json.dumps(value, ensure_ascii=False, default=str)
