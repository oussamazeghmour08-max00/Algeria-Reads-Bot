# Algeria Reads Project Manifest

## Product
A Telegram-first reading challenge platform for Algeria Reads.

## Current architectural direction
- Clean boundaries: presentation → application services → repositories → database.
- Incremental domain-first organisation.
- Event-driven integration for cross-domain reactions.
- Reusable presentation components.
- Configuration and feature flags instead of hard-coded behaviour.
- Arabic-first, translation-ready text boundaries.

## Non-negotiable rules
1. Stable behaviour is not rewritten without tests.
2. Database changes require Alembic migrations.
3. Handlers should coordinate; services own business rules.
4. Cross-domain reactions should use events rather than circular imports.
5. New features are disabled behind explicit flags when incomplete.
6. Every release updates tests and project documentation.
