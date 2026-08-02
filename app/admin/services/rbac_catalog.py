PERMISSIONS: dict[str, tuple[str, str]] = {
    "manage_readings": ("إدارة القراءات", "reading"),
    "manage_sources": ("إدارة المصادر", "reading"),
    "manage_users": ("إدارة المستخدمين", "users"),
    "manage_admins": ("إدارة المشرفين والأدوار", "admins"),
    "manage_settings": ("تعديل إعدادات البوت", "settings"),
    "manage_notifications": ("إدارة الإشعارات", "notifications"),
    "manage_points": ("إدارة النقاط والتفاعل", "points"),
    "manage_maintenance": ("إدارة الصيانة", "system"),
    "view_statistics": ("عرض الإحصائيات", "statistics"),
    "create_backups": ("إنشاء النسخ الاحتياطية", "backups"),
    "restore_backups": ("استعادة النسخ الاحتياطية", "backups"),
    "view_logs": ("عرض السجلات", "system"),
}

ROLE_DEFINITIONS: dict[str, dict] = {
    "owner": {
        "label": "👑 المالك",
        "description": "جميع الصلاحيات وحماية كاملة للحساب.",
        "level": 0,
        "permissions": set(PERMISSIONS),
    },
    "admin": {
        "label": "🛠 المدير",
        "description": "إدارة القراءات والمستخدمين والإعدادات التشغيلية.",
        "level": 10,
        "permissions": set(PERMISSIONS) - {"restore_backups"},
    },
    "content_manager": {
        "label": "📝 مسؤول المحتوى",
        "description": "إنشاء وإدارة القراءات والمصادر.",
        "level": 30,
        "permissions": {"manage_readings", "manage_sources", "view_statistics"},
    },
    "moderator": {
        "label": "🛡 المشرف",
        "description": "إدارة المجتمع والمستخدمين والإشعارات.",
        "level": 40,
        "permissions": {"manage_users", "manage_notifications", "view_statistics"},
    },
    "analyst": {
        "label": "📊 المحلل",
        "description": "عرض الإحصائيات والسجلات فقط.",
        "level": 60,
        "permissions": {"view_statistics", "view_logs"},
    },
}

LEGACY_ROLE_MAP = {
    "super_admin": "admin",
    "community_manager": "moderator",
    "viewer": "analyst",
}
