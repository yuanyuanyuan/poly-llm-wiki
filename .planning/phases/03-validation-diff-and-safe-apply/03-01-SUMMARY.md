---
phase: 03-validation-diff-and-safe-apply
plan: 01
subsystem: manifest
tags: [manifest, validation, normalization, warnings, pytest]
requires:
  - phase: 02-ingest-preview-compilation
    provides: immutable preview batches and frozen manifest scaffolds
provides:
  - Validated batch manifest pipeline with field inference and warning/error normalization
  - `polywiki manifest` CLI command with `draft_manifest.json` fallback behavior
  - Focused tests for normalization, validation failure persistence, and template errors
affects: [phase-3, manifest, diff, confirm, abort]
tech-stack:
  added: []
  patterns: [validated-batch-first, preview-content-refresh, stable-warning-codes]
key-files:
  created: [src/polywiki/manifest/__init__.py, src/polywiki/manifest/models.py, src/polywiki/manifest/service.py, src/polywiki/commands/manifest.py, tests/test_manifest.py]
  modified: [src/polywiki/cli.py]
key-decisions:
  - "Treat `draft_manifest.json` as preferred input but fall back to the Phase 2 `manifest.json` so existing preview batches remain valid."
  - "Refresh non-delete manifest content from the preview tree before validation so review/apply commands see what humans actually edited."
patterns-established:
  - "Schema failures, duplicate paths, invalid targets, and impossible deletes stop the pipeline with explicit error details."
  - "Missing required sections, banned terms, and normalized action changes stay as warnings attached to the validated manifest."
requirements-completed: [PREV-03, PREV-04, PREV-05, RULE-02]
duration: 3 min
completed: 2026-04-15T12:34:36Z
---

# Phase 3 Plan 01: Manifest Validation Summary

**Validated batch manifests with field inference, warning normalization, and a runnable `polywiki manifest` command**

## Performance

- **Duration:** 3 min
- **Started:** 2026-04-15T12:31:30Z
- **Completed:** 2026-04-15T12:34:36Z
- **Tasks:** 3
- **Files modified:** 6

## Accomplishments

- Added a manifest validation package that loads batch JSON, normalizes fields, and emits stable warnings/errors.
- Implemented `polywiki manifest <batch-id> --json` with `manifest_errors.json` persistence on validation failures.
- Added tests covering content refresh from preview files, validation failure handling, and template-missing errors.

## Task Commits

Each task was committed atomically:

1. **Task 1: Add manifest validation models, service, and CLI command** - `282bd03` (feat)
2. **Task 2: Add manifest normalization and validation coverage** - `65587f1` (test)

## Files Created/Modified

- `src/polywiki/manifest/models.py` - Defines validated batch results plus command error/result envelopes.
- `src/polywiki/manifest/service.py` - Loads batch manifest sources, validates/normalizes changes, and writes validated manifests or error reports.
- `src/polywiki/manifest/__init__.py` - Exports the manifest validation API surface.
- `src/polywiki/commands/manifest.py` - Exposes the `manifest` command with human and JSON output.
- `src/polywiki/cli.py` - Registers the new command in the root Typer app.
- `tests/test_manifest.py` - Verifies normalization, warning generation, and validation error persistence.

## Decisions Made

- Allowed the reserved `template: "index"` path for `wiki/index.md` so later confirm/index flows can pass special index updates without tripping template validation.
- Kept detailed validation payloads local to the manifest command instead of retrofitting the global error envelope early.

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

Plan `03-02` can now reuse the validated batch contract for diff generation instead of comparing raw directories blindly.
Confirm and abort can also build on the manifest error codes and normalized actions already locked here.

---
*Phase: 03-validation-diff-and-safe-apply*
*Completed: 2026-04-15*
