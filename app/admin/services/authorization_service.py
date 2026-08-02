from app.admin.services.permission_service import PermissionService


class AuthorizationError(PermissionError):
    pass


class AuthorizationService:
    def __init__(self, permission_service: PermissionService) -> None:
        self.permission_service = permission_service

    async def require(self, telegram_id: int, permission: str) -> None:
        if not await self.permission_service.has_permission(telegram_id, permission):
            raise AuthorizationError("ليس لديك صلاحية لتنفيذ هذه العملية.")
