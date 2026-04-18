---
phase: 03-validation-diff-and-safe-apply
plan: 03
subsystem: apply
tags: [confirm, git, rollback, index, pytest]
requires:
  - phase: 03-validation-diff-and-safe-apply
    provides: validated manifests, diffing, and index helpers
provides:
  - `polywiki confirm` apply flow with dirty-worktree guard
  - Git-backed staging/commit path plus rollback on commit failure
  - Temp-repo integration tests for success, dirty guard, and failed commit recovery
affects: [phase-3, confirm, abort, git-safety]
tech-stack:
  added: []
  patterns: [thin-git-adapter, wiki-backup-rollback, index-aware-confirm]
key-files:
  created: [src/polywiki/apply/git.py, src/polywiki/apply/service.py, src/polywiki/commands/confirm.py, tests/test_confirm_cli.py]
  modified: [src/polywiki/cli.py]
key-decisions:
  - "Snapshot `wiki/` before applying a batch so commit-failure rollback can restore the exact pre-confirm filesystem state."
  - "Commit messages keep a stable `[polywiki] confirm <batch>` subject and record index behavior in the commit body."
patterns-established:
  - "Dirty `wiki/` is a hard precondition failure before any manifest validation or file writes occur."
  - "Confirm applies non-index changes first, then writes a deterministic `index.md`, stages `wiki/`, and commits atomically."
requirements-completed: [CONF-02, CONF-03, CONF-04]
duration: 3 min
completed: 2026-04-15T12:39:56Z
---

# Phase 3 Plan 03: Confirm Flow Summary

**Git-safe batch confirmation with dirty-worktree blocking and automatic rollback on commit failure**

## Performance

- **Duration:** 3 min
- **Started:** 2026-04-15T12:37:40Z
- **Completed:** 2026-04-15T12:39:56Z
- **Tasks:** 3
- **Files modified:** 5

## Accomplishments

- Added a thin Git adapter for dirty checks, staging, commit creation, and HEAD restoration helpers.
- Implemented `polywiki confirm <batch-id>` with validated-batch apply logic and deterministic `index.md` writing.
- Added temp-repo tests covering success, dirty-worktree rejection, and rollback after commit failure.

## Task Commits

Each task was committed atomically:

1. **Task 1: Add confirm apply flow and Git safety helpers** - `a5b3ae0` (feat)
2. **Task 2: Add confirm Git integration coverage** - `4c67946` (test)

## Files Created/Modified

- `src/polywiki/apply/git.py` - Wraps Git status, staging, commit, and restore behavior for `wiki/`.
- `src/polywiki/apply/service.py` - Applies validated batches, snapshots/restores `wiki/`, and returns confirm results.
- `src/polywiki/commands/confirm.py` - Exposes the confirm command with human and JSON output.
- `src/polywiki/cli.py` - Registers the `confirm` command.
- `tests/test_confirm_cli.py` - Verifies success, dirty-worktree blocking, and rollback on commit failure in temp repos.

## Decisions Made

- Used a temporary filesystem backup for `wiki/` rollback instead of depending solely on Git pathspec restore semantics, because empty or newly-created wiki trees are common in the MVP.
- Counted `files_written` as validated batch changes plus the regenerated `index.md` so the result reflects the whole confirm side effect.

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

Plan `03-04` can now reuse the Git restore helper and batch-location logic to implement `abort` cleanly.
After abort lands, Phase 3 will have the full safe review/apply loop required by the roadmap.

---
*Phase: 03-validation-diff-and-safe-apply*
*Completed: 2026-04-15*
