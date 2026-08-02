# إصلاح زر إدارة القراءات بعد RBAC

سبب المشكلة: نسخة RBAC أعادت ملف التوافق القديم `app/handlers/admin.py`، فلم يتم تسجيل راوتر إدارة القراءات، كما بقي callback `admin:daily_posts` ضمن placeholder العام.

الإصلاح:
- استعادة وحدة `app/admin/reading/` كاملة.
- تسجيل reading router قبل main admin router.
- إزالة `admin:daily_posts` من placeholder العام.

لا يحتاج Migration.
