# المساهمة في Algeria Reads Bot

## قبل البدء

1. اقرأ `project/00_PROJECT_MANIFEST.md` ووثائق المعمارية.
2. أنشئ Issue أو اربط التغيير بمهمة واضحة.
3. لا تعمل مباشرة على `main`.

## الفروع

- `main`: الإصدارات المستقرة فقط.
- `develop`: تكامل الإصدار القادم.
- `feature/<name>`: ميزة جديدة.
- `fix/<name>`: إصلاح عادي.
- `hotfix/<name>`: إصلاح إنتاج عاجل.

## إعداد البيئة

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
Copy-Item .env.example .env
```

ضع القيم المحلية داخل `.env` ولا ترفعه إلى Git.

## الفحوصات المطلوبة

```powershell
python -m pytest -q
python health_check.py
python smoke_test.py
alembic heads
alembic current
```

## قواعد الكود

- استخدم Type Hints.
- أبقِ Handlers رفيعة وانقل منطق الأعمال إلى Services.
- لا تنفذ SQL داخل Handler.
- لا تعدّل قاعدة البيانات دون Migration.
- أضف اختبارًا لأي منطق جديد أو إصلاح Regression.
- حافظ على التوافق الخلفي ما لم يوثق التغيير بوضوح.

## رسائل Commit

أمثلة:

```text
feat(dashboard): add streak widget
fix(renderer): preserve class-level render compatibility
test(reading): cover late completion boundary
docs(release): document v0.9.4 beta
```
