---
phase: 02-ingest-preview-compilation
plan: 03
subsystem: cli
tags: [typer, cli, json, preview, pytest]
requires:
  - phase: 02-ingest-preview-compilation
    provides: preview proposal models, batch compiler, and manifest writer
provides:
  - Runnable `polywiki ingest <path> --json` command
  - Stable preview report with batch metadata and proposed pages
  - Error-envelope mapping for `empty_raw` ingest failures
affects: [phase-2, phase-3, cli, ingest, json-contract]
tech-stack:
  added: []
  patterns: [thin-command-orchestration, stable-json-preview-report, project-root-discovery]
key-files:
  created: [src/polywiki/commands/ingest.py, tests/test_ingest_cli.py]
  modified: [src/polywiki/cli.py]
key-decisions:
  - "Keep `ingest_command` orchestration-only by composing existing discovery, suggestion, proposal, and batch services."
  - "Serialize the same `PreviewBatchResult` model for JSON output that the batch compiler returns so the CLI contract cannot drift from disk artifacts."
patterns-established:
  - "Project-root discovery walks from the current working directory and the input path to find the nearest scaffolded PolyWiki root."
  - "CLI errors use shared `ErrorEnvelope` payloads while success responses come from structured ingest result models."
requirements-completed: [INGT-01]
duration: 4 min
completed: 2026-04-15T12:16:45Z
---

# Phase 2 Plan 03: Ingest CLI Summary

**Runnable `polywiki ingest` command with stable preview JSON output and repeat-run batch immutability**

## Performance

- **Duration:** 4 min
- **Started:** 2026-04-15T12:12:00Z
- **Completed:** 2026-04-15T12:16:45Z
- **Tasks:** 3
- **Files modified:** 3

## Accomplishments

- Added the `ingest` Typer command and registered it in the root CLI.
- Wired the CLI to discovery, template suggestion, preview proposal building, and immutable batch compilation.
- Added subprocess coverage for JSON output, repeated runs, and `empty_raw` error mapping.

## Task Commits

Each task was committed atomically:

1. **Task 1: Add the ingest command surface and stable preview report** - `4ee5104` (feat)
2. **Task 2: Add CLI coverage for repeated ingest runs and `empty_raw` mapping** - `c55349e` (test)

## Files Created/Modified

- `src/polywiki/commands/ingest.py` - Resolves the project root, loads project rules, runs the ingest pipeline, and emits human/JSON output.
- `src/polywiki/cli.py` - Registers the new `ingest` command.
- `tests/test_ingest_cli.py` - Exercises init+ingest flows, repeat-run immutability, and JSON error handling via subprocess.

## Decisions Made

- Allowed project-root discovery from either the current working directory or the source path ancestry so CLI invocation stays flexible without adding a new flag.
- Reused `PreviewBatchResult` as the operator-facing JSON contract instead of hand-assembling CLI dictionaries.

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

Phase 2 now ends with a runnable ingest loop: supported raw inputs produce a new preview batch, a manifest, and a stable JSON report.
Phase 3 can build validation and apply flows directly on top of the emitted preview/manifest artifacts.

---
*Phase: 02-ingest-preview-compilation*
*Completed: 2026-04-15*
