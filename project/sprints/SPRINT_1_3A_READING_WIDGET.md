# Sprint 1.3A — Reading Widget

## Goal
Extract the active challenge and today's reading presentation from `DashboardRenderer` into a reusable widget without changing user-visible behavior or callback contracts.

## Changes
- Added the `DashboardWidget` protocol.
- Added `ReadingWidget` and the page-range formatter.
- Updated `DashboardRenderer` to compose the reading widget.
- Kept `render_dashboard()` as a backward-compatible entry point.
- Added isolated widget tests for all reading states.

## Database impact
None.

## Acceptance criteria
- Existing dashboard rendering remains compatible.
- The reading section is independently testable.
- No migration or callback changes are introduced.
