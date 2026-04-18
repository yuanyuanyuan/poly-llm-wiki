---
phase: 02-ingest-preview-compilation
plan: 02
subsystem: ingest
tags: [preview, manifest, uuid, markdown, pytest]
requires:
  - phase: 01-foundation-rule-system
    provides: template registry, scaffolded preview root, and structured project rules
  - phase: 02-ingest-preview-compilation
    provides: raw discovery and deterministic template suggestions
provides:
  - Proposal-driven preview markdown rendering with required H2 scaffolds
  - Immutable `.polywiki/preview/<uuid>/` batch compilation
  - Frozen `manifest.json` v0.1 emission aligned with preview files
affects: [phase-2, phase-3, ingest, preview, manifest]
tech-stack:
  added: []
  patterns: [proposal-driven-preview-rendering, immutable-preview-batches, shared-manifest-source-of-truth]
key-files:
  created: [src/polywiki/ingest/manifest.py, src/polywiki/ingest/preview.py, tests/test_ingest_preview.py]
  modified: [src/polywiki/ingest/__init__.py, src/polywiki/ingest/models.py]
key-decisions:
  - "Use one `PageProposal` record to drive both preview markdown files and manifest `changes[]` entries so phase 3 sees one consistent contract."
  - "Derive preview output paths as `wiki/{template}_{source_stem}.md` and detect `create` versus `update` from the live `wiki/` tree."
patterns-established:
  - "Preview rendering seeds normalized source text into the first required template section and leaves later sections explicitly editable."
  - "Each ingest compilation writes a fresh UUIDv4 batch under `.polywiki/preview/` without mutating prior batches."
requirements-completed: [PREV-01, PREV-02, INGT-04]
duration: 4 min
completed: 2026-04-15T12:16:45Z
---

# Phase 2 Plan 02: Preview Batch Summary

**Immutable preview batches with proposal-aligned markdown drafts and frozen `manifest.json` output**

## Performance

- **Duration:** 4 min
- **Started:** 2026-04-15T12:09:00Z
- **Completed:** 2026-04-15T12:16:45Z
- **Tasks:** 3
- **Files modified:** 5

## Accomplishments

- Added explicit ingest models for page proposals, preview pages, warnings, and batch results.
- Implemented preview markdown rendering plus UUID batch compilation under `.polywiki/preview/<batch-id>/wiki/`.
- Emitted frozen `manifest.json` output from the same proposal data and locked the behavior with focused tests.

## Task Commits

Each task was committed atomically:

1. **Task 1: Implement preview rendering and manifest compilation** - `60b73c0` (feat)
2. **Task 2: Add immutable batch and manifest coverage** - `1bbb61e` (test)

## Files Created/Modified

- `src/polywiki/ingest/models.py` - Adds proposal, warning, preview page, and batch result models for phase 2 outputs.
- `src/polywiki/ingest/preview.py` - Builds deterministic page proposals, renders editable markdown, and compiles immutable preview batches.
- `src/polywiki/ingest/manifest.py` - Serializes the frozen v0.1 preview manifest contract.
- `src/polywiki/ingest/__init__.py` - Exports the new preview and manifest APIs.
- `tests/test_ingest_preview.py` - Verifies update detection, preview batch creation, manifest contents, and batch immutability.

## Decisions Made

- Preferred `AGENTS.md` template rules for required sections, with template-file heading parsing as the fallback path when a rule entry is absent.
- Aggregated proposal warnings into the batch manifest so operators and later commands see one stable warning surface.

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

Plan `02-03` can now expose `polywiki ingest` by calling the discovery, proposal, and batch services directly.
Phase 3 can also reuse the new manifest and preview models instead of inventing parallel data shapes.

---
*Phase: 02-ingest-preview-compilation*
*Completed: 2026-04-15*
