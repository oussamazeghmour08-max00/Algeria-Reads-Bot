from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.admin.services.rbac_catalog import LEGACY_ROLE_MAP, ROLE_DEFINITIONS
from app.models.admin import Admin, AdminRole, AdminRoleLink


class RoleService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_name(self, name: str) -> AdminRole | None:
        normalized = LEGACY_ROLE_MAP.get(name, name)
        result = await self.session.execute(select(AdminRole).where(AdminRole.name == normalized))
        return result.scalar_one_or_none()

    async def list_roles(self) -> list[AdminRole]:
        result = await self.session.execute(select(AdminRole).order_by(AdminRole.level, AdminRole.id))
        return list(result.scalars().all())

    async def roles_for_admin(self, admin_id: int) -> list[AdminRole]:
        result = await self.session.execute(
            select(AdminRole)
            .join(AdminRoleLink, AdminRoleLink.role_id == AdminRole.id)
            .where(AdminRoleLink.admin_id == admin_id, AdminRole.is_active.is_(True))
            .order_by(AdminRole.level)
        )
        return list(result.scalars().all())

    async def assign_primary_role(self, admin: Admin, role_name: str, *, assigned_by: int | None = None) -> AdminRole:
        role = await self.get_by_name(role_name)
        if role is None or not role.is_active:
            raise ValueError("الدور غير موجود أو غير نشط.")

        current_roles = await self.roles_for_admin(admin.id)
        if any(item.name == "owner" for item in current_roles) and role.name != "owner":
            owners = await self.count_admins_with_role("owner")
            if owners <= 1:
                raise ValueError("لا يمكن تغيير دور آخر مالك للنظام.")

        await self.session.execute(delete(AdminRoleLink).where(AdminRoleLink.admin_id == admin.id))
        self.session.add(AdminRoleLink(admin_id=admin.id, role_id=role.id, assigned_by_telegram_id=assigned_by))
        admin.role = role.name
        await self.session.commit()
        await self.session.refresh(admin)
        return role

    async def count_admins_with_role(self, role_name: str) -> int:
        result = await self.session.execute(
            select(func.count(AdminRoleLink.id))
            .join(AdminRole, AdminRole.id == AdminRoleLink.role_id)
            .join(Admin, Admin.id == AdminRoleLink.admin_id)
            .where(AdminRole.name == role_name, Admin.is_active.is_(True))
        )
        return int(result.scalar_one())
