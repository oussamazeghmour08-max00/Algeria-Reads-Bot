# سجل التغييرات

## Unreleased

### Added
- مجلد إدارة المشروع ووثائق المرحلة 0.
- تقرير خط الأساس وخطة التنفيذ.
- `.gitignore` آمن.
- نسخة احتياطية مرحلية لقاعدة البيانات.

### Changed
- استبعاد `.venv` و`.env` وملفات Cache من حزمة المرحلة 0.

### Fixed
- لا توجد تغييرات وظيفية على كود البوت في المرحلة 0.

## v0.9.1 — Stage 1 Stability

### Added
- Automated ORM, migration, time policy, configuration and notification tests.
- Runtime health check command.
- Grouped configuration model.

### Fixed
- Missing `NotificationService.important_event` compatibility method.
- Expired callback-query errors can no longer fail completed reading actions.
- Reading lateness now uses the shared Algeria time policy.
- Sanitized example Telegram credentials.

### Changed
- Archived obsolete root-level file copies under `project/legacy/root-files`.

## v0.9.2 - Stage 2 Home Dashboard
- Added a dedicated dashboard package.
- Replaced the static `/start` menu with a dynamic reader home screen.
- Added dashboard states and contextual actions.
- Added direct dashboard refresh after on-time reading completion.
- Added dashboard renderer and keyboard tests.
