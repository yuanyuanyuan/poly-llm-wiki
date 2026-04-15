---
phase: 04-hardening-json-contracts-and-demo
plan: 03
subsystem: cleanup-and-onboarding
tags: [cleanup, docs, demo, onboarding, source-install]
requires:
  - phase: 04-hardening-json-contracts-and-demo
    plan: 01
    provides: shared JSON command behavior
  - phase: 04-hardening-json-contracts-and-demo
    plan: 02
    provides: broader lifecycle regression coverage
provides:
  - `polywiki cleanup` with a 30-day default retention policy
  - Cleanup-specific CLI coverage for stale-vs-fresh preview batches
  - Source-install documentation and a runnable terminal-first demo script
affects: [phase-4, cleanup, docs, demo, onboarding]
tech-stack:
  added: []
  patterns: [age-based-cleanup, explicit-retention-reporting, runnable-demo]
key-files:
  created: [src/polywiki/cleanup/__init__.py, src/polywiki/cleanup/service.py, src/polywiki/commands/cleanup.py, tests/test_cleanup_cli.py, README.md, scripts/demo.sh]
  modified: [src/polywiki/cli.py]
key-decisions:
  - "Implement orphan preview cleanup as an explicit command rather than an implicit side effect of ingest or confirm."
  - "Document source install and keep the demo runnable from the repo via `PYTHONPATH=src` instead of requiring a packaged release."
patterns-established:
  - "Cleanup reports deleted and retained preview batches explicitly in both human and JSON output."
  - "The demo script exercises the real CLI from `init` through `confirm` and leaves the workspace behind for inspection."
requirements-completed: [CONF-06, QUAL-02]
duration: 5 min
completed: 2026-04-15T13:02:38Z
---

# Phase 4 Plan 03: Cleanup and Demo Summary

**Added orphan-preview cleanup plus source-install and demo onboarding artifacts**

## Performance

- **Duration:** 5 min
- **Started:** 2026-04-15T12:57:40Z
- **Completed:** 2026-04-15T13:02:38Z
- **Tasks:** 3
- **Files modified:** 7

## Accomplishments

- Added a new `polywiki cleanup` command backed by `src/polywiki/cleanup/service.py`, using a conservative 30-day default retention window.
- Added cleanup CLI coverage proving stale preview batches are deleted while fresh ones are retained.
- Wrote a source-install README and a runnable `scripts/demo.sh` script that performs `init` → `ingest` → preview edit → `manifest` → `diff` → `confirm`.
- Verified the demo script end-to-end and re-ran the full test suite after the final documentation/demo changes.

## Task Commits

Each task was committed atomically:

1. **Task 1: Implement orphan preview cleanup command** - `0db6ed3` (feat)
2. **Task 2: Add cleanup retention coverage** - `ad3af3e` (test)

## Files Created/Modified

- `src/polywiki/cleanup/service.py` - Implements age-based preview cleanup and structured result reporting.
- `src/polywiki/cleanup/__init__.py` - Exports the cleanup service surface.
- `src/polywiki/commands/cleanup.py` - Adds the CLI entrypoint and human/JSON output for cleanup.
- `src/polywiki/cli.py` - Registers the new `cleanup` command.
- `tests/test_cleanup_cli.py` - Covers stale-vs-fresh preview cleanup behavior.
- `README.md` - Documents source install, quickstart, JSON contracts, cleanup usage, and the demo entrypoint.
- `scripts/demo.sh` - Provides a terminal-first reproducible demo from raw note to confirmed wiki commit.

## Decisions Made

- Used preview directory modification time as the v1.0 cleanup signal instead of inventing extra retention metadata.
- Kept the demo script repo-local and inspectable, leaving the temp workspace intact so users can examine the resulting preview and wiki files.

## Deviations from Plan

None.

## Issues Encountered

- The first demo-script JSON parsing helper consumed a here-doc instead of piped CLI output; switching to `python -c` stdin parsing fixed the end-to-end run.

## User Setup Required

None beyond Python 3.12+ and Git for real source installs.

## Next Phase Readiness

Phase 4 is complete and v1.0 hardening goals are satisfied. The roadmap can now be marked fully complete and the project can move to milestone wrap-up or shipping tasks.

---
*Phase: 04-hardening-json-contracts-and-demo*
*Completed: 2026-04-15*
