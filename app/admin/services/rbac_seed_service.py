from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.admin.services.rbac_catalog import LEGACY_ROLE_MAP, PERMISSIONS, ROLE_DEFINITIONS
from app.models.admin import Admin, AdminRole, AdminRoleLink, Permission, RolePermission


class RBACSeedService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def seed(self) -> None:
        permission_models: dict[str, Permission] = {}
        for code, (label, category) in PERMISSIONS.items():
            result = await self.session.execute(select(Permission).where(Permission.code == code))
            model = result.scalar_one_or_none()
            if model is None:
                model = Permission(code=code, label=label, category=category, is_active=True)
                self.session.add(model)
                await self.session.flush()
            permission_models[code] = model

        role_models: dict[str, AdminRole] = {}
        for name, definition in ROLE_DEFINITIONS.items():
            result = await self.session.execute(select(AdminRole).where(AdminRole.name == name))
            role = result.scalar_one_or_none()
            if role is None:
                role = AdminRole(
                    name=name,
                    label=definition["label"],
                    description=definition["description"],
                    level=definition["level"],
                    is_system=True,
                    is_active=True,
                )
                self.session.add(role)
                await self.session.flush()
            role_models[name] = role

            existing = await self.session.execute(select(RolePermission.permission_id).where(RolePermission.role_id == role.id))
            existing_ids = set(existing.scalars().all())
            for code in definition["permissions"]:
                permission = permission_models[code]
                if permission.id not in existing_ids:
                    self.session.add(RolePermission(role_id=role.id, permission_id=permission.id))

        admins = await self.session.execute(select(Admin))
        for admin in admins.scalars().all():
            links = await self.session.execute(select(AdminRoleLink.id).where(AdminRoleLink.admin_id == admin.id).limit(1))
            if links.scalar_one_or_none() is not None:
                continue
            normalized = LEGACY_ROLE_MAP.get(admin.role, admin.role)
            role = role_models.get(normalized, role_models["analyst"])
            admin.role = role.name
            self.session.add(AdminRoleLink(admin_id=admin.id, role_id=role.id, assigned_by_telegram_id=admin.added_by_telegram_id))

        await self.session.commit()
