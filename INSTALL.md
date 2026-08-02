# Achievement Models and Migration

انسخ محتويات الحزمة فوق جذر المشروع، ثم نفذ:

```powershell
python -m pytest -q
alembic upgrade head
alembic current
alembic heads
python health_check.py
python smoke_test.py
```

يجب أن يكون رأس Alembic الجديد:

```text
l2b3c4d5e6f7 (head)
```

لا تشغّل `alembic revision --autogenerate` لأن ملف Migration جاهز داخل الحزمة.
