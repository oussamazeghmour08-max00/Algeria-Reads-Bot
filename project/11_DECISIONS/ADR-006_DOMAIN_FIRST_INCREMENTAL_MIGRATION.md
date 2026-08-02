# ADR-006: Incremental Domain-First Migration

## Status
Accepted.

## Decision
Algeria Reads adopts a simplified domain-first architecture, but migration is incremental. Existing stable modules are not moved solely for cosmetic consistency. A module moves into a domain only when its public behaviour is covered by tests and the move can be released without breaking imports or database compatibility.

## Consequences
- `app/domains/` begins as a set of migration boundaries.
- Existing `services`, `repositories`, `handlers`, and models continue working.
- New cross-cutting foundations live in `app/core`, `app/events`, `app/i18n`, and `app/ui`.
- Each future move requires tests, release notes, and backward-compatible imports when necessary.
