from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.admin import Admin, AdminPermission


ROLE_LABELS = {
    "owner": "👑 المالك",
    "super_admin": "🛡 مدير عام",
    "content_manager": "📝 مسؤول المحتوى",
    "community_manager": "👥 مسؤول المجتمع",
    "viewer": "👁 مراقب",
}

ROLE_ORDER = {"owner": 0, "super_admin": 1, "content_manager": 2, "community_manager": 3, "viewer": 4}


class AdminService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def bootstrap_from_env(self) -> None:
        if not settings.admin_ids:
            return
        for index, telegram_id in enumerate(settings.admin_ids):
            result = await self.session.execute(select(Admin).where(Admin.telegram_id == telegram_id))
            admin = result.scalar_one_or_none()
            role = "owner" if index == 0 else "super_admin"
            if admin is None:
                self.session.add(Admin(
                    telegram_id=telegram_id,
                    full_name=("مالك البوت" if index == 0 else f"مشرف {telegram_id}"),
                    role=role,
                    is_active=True,
                    added_by_telegram_id=(None if index == 0 else settings.admin_ids[0]),
                ))
            elif index == 0 and admin.role != "owner":
                admin.role = "owner"
                admin.is_active = True
        await self.session.commit()

    async def get_by_telegram_id(self, telegram_id: int) -> Admin | None:
        result = await self.session.execute(select(Admin).where(Admin.telegram_id == telegram_id))
        return result.scalar_one_or_none()

    async def get_by_id(self, admin_id: int) -> Admin | None:
        return await self.session.get(Admin, admin_id)

    async def is_admin(self, telegram_id: int) -> bool:
        admin = await self.get_by_telegram_id(telegram_id)
        return admin is not None and admin.is_active

    async def list_admins(self) -> list[Admin]:
        result = await self.session.execute(select(Admin))
        admins = list(result.scalars().all())
        return sorted(admins, key=lambda item: (ROLE_ORDER.get(item.role, 99), item.created_at, item.id))

    async def add_admin(self, *, telegram_id: int, full_name: str, role: str, added_by: int, username: str | None = None) -> Admin:
        if role not in ROLE_LABELS or role == "owner":
            raise ValueError("الرتبة غير صالحة.")
        if await self.get_by_telegram_id(telegram_id):
            raise ValueError("هذا المستخدم مضاف بالفعل إلى المشرفين.")
        admin = Admin(telegram_id=telegram_id, full_name=full_name.strip(), username=username, role=role, is_active=True, added_by_telegram_id=added_by)
        self.session.add(admin)
        await self.session.commit()
        await self.session.refresh(admin)
        return admin

    async def change_role(self, admin_id: int, role: str) -> Admin:
        admin = await self.get_by_id(admin_id)
        if admin is None:
            raise ValueError("المشرف غير موجود.")
        if admin.role == "owner":
            raise ValueError("لا يمكن تغيير رتبة المالك.")
        if role not in ROLE_LABELS or role == "owner":
            raise ValueError("الرتبة غير صالحة.")
        admin.role = role
        await self.session.execute(delete(AdminPermission).where(AdminPermission.admin_id == admin.id))
        await self.session.commit()
        await self.session.refresh(admin)
        return admin

    async def toggle_active(self, admin_id: int) -> Admin:
        admin = await self.get_by_id(admin_id)
        if admin is None:
            raise ValueError("المشرف غير موجود.")
        if admin.role == "owner":
            raise ValueError("لا يمكن تعطيل المالك.")
        admin.is_active = not admin.is_active
        await self.session.commit()
        await self.session.refresh(admin)
        return admin

    async def remove_admin(self, admin_id: int) -> Admin:
        admin = await self.get_by_id(admin_id)
        if admin is None:
            raise ValueError("المشرف غير موجود.")
        if admin.role == "owner":
            raise ValueError("لا يمكن حذف المالك.")
        await self.session.delete(admin)
        await self.session.commit()
        return admin
