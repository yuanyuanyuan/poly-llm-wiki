---
phase: 03-validation-diff-and-safe-apply
plan: 04
subsystem: apply
tags: [abort, cleanup, git, recovery, pytest]
requires:
  - phase: 03-validation-diff-and-safe-apply
    provides: confirm rollback helpers and Git restore utilities
provides:
  - `polywiki abort` batch cleanup command
  - Reusable dirty-wiki restore path for failed confirm cleanup
  - Tests for clean and dirty abort recovery
affects: [phase-3, abort, recovery, phase-4]
tech-stack:
  added: []
  patterns: [shared-recovery-helper, preview-deletion-cleanup, json-abort-report]
key-files:
  created: [src/polywiki/commands/abort.py, tests/test_abort_cli.py]
  modified: [src/polywiki/apply/service.py, src/polywiki/cli.py]
key-decisions:
  - "Abort reuses the same Git restore helper as confirm so cleanup semantics do not drift."
  - "Abort always returns explicit preview and wiki restoration flags, even when `wiki/` was already clean."
patterns-established:
  - "Batch cleanup checks preview existence first, then conditionally restores `wiki/`, then removes the preview directory."
  - "Recovery commands keep JSON output small and deterministic for operator automation."
requirements-completed: [CONF-05]
duration: 2 min
completed: 2026-04-15T12:41:51Z
---

# Phase 3 Plan 04: Abort Recovery Summary

**Abort cleanup command that deletes preview batches and restores dirty `wiki/` state back to HEAD**

## Performance

- **Duration:** 2 min
- **Started:** 2026-04-15T12:40:10Z
- **Completed:** 2026-04-15T12:41:51Z
- **Tasks:** 2
- **Files modified:** 4

## Accomplishments

- Added `polywiki abort <batch-id>` with machine-readable success/error output.
- Reused the shared recovery helper to restore dirty `wiki/` content before deleting the preview batch.
- Added temp-repo tests for clean preview deletion and dirty wiki restoration.

## Task Commits

Each task was committed atomically:

1. **Task 1: Add abort recovery flow** - `459aa28` (feat)
2. **Task 2: Add abort recovery coverage** - `e1c8b78` (test)

## Files Created/Modified

- `src/polywiki/apply/service.py` - Adds `abort_batch()` on top of the shared recovery logic.
- `src/polywiki/commands/abort.py` - Exposes the abort command with human and JSON output.
- `src/polywiki/cli.py` - Registers the `abort` command.
- `tests/test_abort_cli.py` - Verifies clean and dirty abort flows in temporary Git repos.

## Decisions Made

- Kept abort semantics simple: delete the batch, restore `wiki/` if needed, and do not try to preserve manual preview edits that the user explicitly chose to discard.
- Reused the generic `ErrorEnvelope` for abort errors because the command only needs stable code/message output in the MVP.

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

Phase 3 now ships the full manifest → diff → confirm → abort loop promised by the roadmap.
Phase 4 can focus on contract hardening, broader coverage audits, cleanup policy, and onboarding/docs work.

---
*Phase: 03-validation-diff-and-safe-apply*
*Completed: 2026-04-15*
