# 🇩🇿 Algeria Reads Bot

بوت تيليجرام لإدارة تحديات القراءة اليومية، الأجندات، التوثيق، التحفيز، لوحات الصدارة، الجوائز والإدارة.

## الحالة

- مرحلة التطوير: ما قبل `v1.0`
- الخط الزمني الحالي: Dashboard ثم Reading Engine ثم بقية أنظمة النسخة الأولى
- التوقيت الرسمي: `Africa/Algiers`

## المتطلبات

- Python 3.13 أو 3.14
- SQLite في النسخة الحالية
- Telegram Bot Token

## التشغيل على Windows

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
Copy-Item .env.example .env
alembic upgrade head
python main.py
```

## الفحوصات

```powershell
python -m pytest -q
python health_check.py
python smoke_test.py
alembic heads
alembic current
```

## بنية المشروع

- `app/`: الكود البرمجي.
- `migrations/`: Alembic migrations.
- `tests/`: اختبارات الوحدة والانحدار.
- `project/`: الوثائق والقرارات والإصدارات.
- `data/`: قاعدة البيانات المحلية، غير مرفوعة إلى Git.

## الأمان

لا ترفع `.env` أو `BOT_TOKEN` أو قاعدة بيانات الإنتاج. راجع `SECURITY.md`.

## المساهمة

راجع `CONTRIBUTING.md` و`GITHUB_SETUP.md` قبل إنشاء أول Pull Request.
