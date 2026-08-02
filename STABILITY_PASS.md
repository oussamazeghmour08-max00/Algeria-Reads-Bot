# Algeria Reads v1.5 — Compatibility & Stability Pass

هذا التحديث يراجع التوافق بين Windows وLinux وmacOS ويضيف أدوات تشخيص سريعة.

## ما تم تنفيذه

- توحيد مسارات المشروع باستخدام `pathlib`.
- إنشاء مجلدات `data`, `logs`, `backups`, `tmp` تلقائيًا.
- نظام Logs دوّار يعمل على الأنظمة الثلاثة.
- ملفات `logs/bot.log` و`logs/errors.log`.
- إزالة الاعتماد المباشر على مسارات نظام ثابتة.
- الإبقاء على قياس الذاكرة متعدد المنصات.
- إضافة اختبارات Smoke Tests من لوحة الإدارة.
- إضافة أمر مستقل: `python smoke_test.py`.
- تنظيف ملفات `__pycache__` و`.pyc` من حزمة التحديث.

## التشغيل

```powershell
python smoke_test.py
python main.py
```

من لوحة الإدارة:

`/admin` ← `🩺 فحص النظام` ← `🧪 اختبارات الاستقرار`
