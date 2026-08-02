# إعداد GitHub لمشروع Algeria Reads

## 1. إنشاء المستودع المحلي

نفذ من جذر المشروع:

```powershell
git init
git branch -M main
git add .
git commit -m "chore: establish Algeria Reads GitHub baseline"
```

## 2. إنشاء المستودع على GitHub

أنشئ Repository فارغًا باسم `Algeria-Reads-Bot` دون README أو `.gitignore` إضافي، ثم:

```powershell
git remote add origin https://github.com/USERNAME/Algeria-Reads-Bot.git
git push -u origin main
```

## 3. فرع التطوير

```powershell
git checkout -b develop
git push -u origin develop
```

## 4. حماية الفروع

في GitHub: Settings → Branches أو Rulesets.

لـ `main`:

- Require a pull request before merging.
- Require status checks to pass.
- اختر Job الخاص بـ CI.
- Require conversation resolution.
- منع Force Push والحذف.

لـ `develop`:

- Require status checks.
- يفضل Pull Request عند وجود أكثر من مطور.

## 5. Secrets

لا يحتاج CI الحالي إلى توكن حقيقي. عند إضافة النشر لاحقًا، خزّن القيم في:

Settings → Secrets and variables → Actions

ولا تكتبها داخل Workflow.

## 6. أول إصدار

بعد اعتماد النسخة الحالية:

```powershell
git checkout main
git tag -a v0.9.4-beta1 -m "Dashboard widgets baseline"
git push origin v0.9.4-beta1
```

ثم أنشئ GitHub Release من الوسم.
