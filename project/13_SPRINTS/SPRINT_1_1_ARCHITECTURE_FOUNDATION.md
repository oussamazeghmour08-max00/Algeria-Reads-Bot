# Sprint 1.1 — Architecture Foundation

## Goal
Introduce production-safe architectural primitives without rewriting stable features.

## Added
- Core result and exception types.
- Feature flags.
- In-process async event bus.
- Translation boundary.
- UI design tokens and reusable components.
- Domain migration boundaries.
- Architecture tests and ADR-006.

## Not changed
- Database schema.
- Alembic history.
- Existing Telegram callback values.
- Reading and leaderboard behaviour.

## Definition of Done
- Existing tests pass.
- New architecture tests pass.
- ORM and Alembic remain unchanged.
- Bot remains startable with the existing `.env`.
