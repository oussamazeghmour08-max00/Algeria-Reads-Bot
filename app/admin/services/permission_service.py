from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.admin import Admin, AdminPermission


ROLE_PERMISSIONS: dict[str, set[str]] = {
    "owner": {"*"},
    "super_admin": {"manage_readings", "manage_sources", "manage_users", "manage_admins", "manage_settings", "manage_notifications", "manage_points", "manage_maintenance", "view_statistics", "create_backups", "restore_backups", "view_logs"},
    "content_manager": {"manage_readings", "manage_sources", "view_statistics"},
    "community_manager": {"manage_users", "manage_notifications", "view_statistics"},
    "viewer": {"view_statistics"},
}


class PermissionService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def has_permission(self, telegram_id: int, permission: str) -> bool:
        result = await self.session.execute(select(Admin).where(Admin.telegram_id == telegram_id))
        admin = result.scalar_one_or_none()
        if admin is None or not admin.is_active:
            return False
        role_permissions = ROLE_PERMISSIONS.get(admin.role, set())
        if "*" in role_permissions:
            return True
        override_result = await self.session.execute(
            select(AdminPermission).where(
                AdminPermission.admin_id == admin.id,
                AdminPermission.permission == permission,
            )
        )
        override = override_result.scalar_one_or_none()
        if override is not None:
            return override.is_allowed
        return permission in role_permissions
