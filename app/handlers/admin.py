"""Compatibility entry point for all administration routers."""

from aiogram import Router

from app.admin.handlers.main import router as main_admin_router
from app.admin.reading.handlers import router as reading_admin_router

router = Router()
# More specific reading callbacks must be registered before the general admin router.
router.include_router(reading_admin_router)
router.include_router(main_admin_router)

__all__ = ["router"]
