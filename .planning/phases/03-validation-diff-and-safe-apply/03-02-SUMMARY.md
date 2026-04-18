---
phase: 03-validation-diff-and-safe-apply
plan: 02
subsystem: apply
tags: [diff, index, unified-diff, markdown, pytest]
requires:
  - phase: 03-validation-diff-and-safe-apply
    provides: validated batch manifests with normalized actions
provides:
  - `polywiki diff` review command with create/update/delete delta reporting
  - Reusable index generation and merge helpers for confirm
  - Tests for diff output and index warning behavior
affects: [phase-3, diff, confirm, index]
tech-stack:
  added: []
  patterns: [validated-batch-diffing, deterministic-index-merge, unified-diff-output]
key-files:
  created: [src/polywiki/apply/__init__.py, src/polywiki/apply/diffing.py, src/polywiki/apply/indexing.py, src/polywiki/commands/diff.py, tests/test_diff_cli.py]
  modified: [src/polywiki/cli.py]
key-decisions:
  - "Generate diffs from the validated manifest rather than raw directory scans so delete actions remain explicit."
  - "Keep index completeness and dead-link detection in reusable helpers before confirm starts writing to `wiki/`."
patterns-established:
  - "Human diff output is standard unified diff text while JSON mode mirrors the same normalized change list."
  - "Index helpers render links from link style, append missing links, and flag dead references deterministically."
requirements-completed: [CONF-01]
duration: 3 min
completed: 2026-04-15T12:37:23Z
---

# Phase 3 Plan 02: Diff and Index Summary

**Preview-vs-wiki diff reporting with reusable index generation and merge helpers**

## Performance

- **Duration:** 3 min
- **Started:** 2026-04-15T12:34:50Z
- **Completed:** 2026-04-15T12:37:23Z
- **Tasks:** 3
- **Files modified:** 6

## Accomplishments

- Added a diff service that compares validated preview batches against the canonical `wiki/` tree.
- Implemented deterministic index helpers for base generation, missing-link completion, and dead-link warnings.
- Added CLI and test coverage for JSON/text diff output plus index helper behavior.

## Task Commits

Each task was committed atomically:

1. **Task 1: Add diff reporting and index helpers** - `926ecf9` (feat)
2. **Task 2: Add diff and index coverage** - `966c7d4` (test)

## Files Created/Modified

- `src/polywiki/apply/diffing.py` - Builds structured diff reports and renders unified diff text.
- `src/polywiki/apply/indexing.py` - Generates `index.md` content, merges required links, and flags dead links.
- `src/polywiki/apply/__init__.py` - Exports apply-layer diff and index helpers.
- `src/polywiki/commands/diff.py` - Exposes the `diff` CLI command.
- `src/polywiki/cli.py` - Registers the new diff command.
- `tests/test_diff_cli.py` - Verifies create/update/delete diff output and index helper warnings.

## Decisions Made

- Used the manifest validation step inside `diff` so review output always reflects normalized actions and preview-refreshed content.
- Scoped dead-link detection to resolvable markdown-style or title-based links instead of inventing a more complex wiki-link resolver early.

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

Plan `03-03` can now reuse the validated batch and index helpers to implement `confirm` without duplicating review logic.
The remaining work is Git safety, apply/rollback behavior, and abort recovery.

---
*Phase: 03-validation-diff-and-safe-apply*
*Completed: 2026-04-15*
