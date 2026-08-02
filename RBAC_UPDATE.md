# Algeria Reads RBAC Foundation

## التثبيت

```powershell
alembic upgrade head
python smoke_test.py
python main.py
```

عند أول تشغيل، ينشئ البوت تلقائيًا الأدوار والصلاحيات ويربط المشرفين الحاليين بها.

## الأدوار الافتراضية

- Owner
- Admin
- Content Manager
- Moderator
- Analyst

## الجداول الجديدة

- `roles`
- `permissions`
- `role_permissions`
- `admin_roles`

تم الاحتفاظ بالحقل القديم `admins.role` للتوافق مع الواجهة الحالية، لكن التحقق الفعلي من الصلاحيات أصبح يعتمد على جداول RBAC.
