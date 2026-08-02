# البنية الحالية

## تدفق التشغيل

`main.py` → `app.bot.run_bot()` → تهيئة Bot/Dispatcher → تسجيل Routers → تهيئة قاعدة البيانات وRBAC → تشغيل Scheduler → Polling.

## الطبقات الحالية

- `app/handlers`: واجهة المستخدم والإدارة القديمة.
- `app/admin`: لوحة الإدارة الجديدة وخدمات RBAC والصحة.
- `app/services`: منطق الأعمال للقراءة والملف والصدارة.
- `app/repositories`: الوصول إلى البيانات لبعض الوحدات.
- `app/models`: نماذج SQLAlchemy.
- `app/scheduler`: جدولة نتائج الصدارة.
- `migrations`: ترحيلات Alembic.

## الاتجاه المعتمد

الهدف ليس إعادة كتابة المشروع، بل نقل المنطق تدريجيًا من Handlers إلى Services ثم Repositories، مع الحفاظ على البيانات والواجهات العاملة.
