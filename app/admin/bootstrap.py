from app.admin.services.admin_service import AdminService
from app.admin.services.settings_service import SettingsService
from app.database.session import AsyncSessionLocal


async def bootstrap_admin_system() -> None:
    async with AsyncSessionLocal() as session:
        await SettingsService(session).seed_defaults()
        await AdminService(session).bootstrap_from_env()
