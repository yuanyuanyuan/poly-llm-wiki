---
phase: 02-ingest-preview-compilation
plan: 01
subsystem: ingest
tags: [pydantic, discovery, heuristics, html, pytest]
requires:
  - phase: 01-foundation-rule-system
    provides: CLI/config/template foundation and strict `AGENTS.md` schema
provides:
  - Supported raw-file discovery for `.md`, `.txt`, and `.html`
  - Deterministic template suggestion models and scoring
  - Focused tests for unsupported filtering and `empty_raw`
affects: [phase-2, ingest, discovery, template-suggestion]
tech-stack:
  added: []
  patterns: [proposal-model-foundation, deterministic-template-scoring, explicit-empty-raw-error]
key-files:
  created: [src/polywiki/ingest/__init__.py, src/polywiki/ingest/models.py, src/polywiki/ingest/discovery.py, src/polywiki/ingest/suggestions.py, tests/test_ingest_discovery.py]
  modified: []
key-decisions:
  - "Treat unsupported raw files as ignorable noise and raise `empty_raw` only after supported-file filtering completes."
  - "Keep heuristic template scoring deterministic and bounded by `project.ingest_types` so suggestions never outrun the project schema."
patterns-established:
  - "Discovery returns normalized `RawSource` records with preview text and leading lines for downstream compilation."
  - "Template suggestions carry both the filename-based `suggested_template` and the boosted `primary_suggestion` for later manifest/report consumers."
requirements-completed: [INGT-02, INGT-03]
duration: 2 min
completed: 2026-04-15T12:08:13Z
---

# Phase 2 Plan 01: Discovery and Suggestion Summary

**Supported raw-file discovery with deterministic template hints for future preview compilation**

## Performance

- **Duration:** 2 min
- **Started:** 2026-04-15T12:06:05Z
- **Completed:** 2026-04-15T12:08:13Z
- **Tasks:** 3
- **Files modified:** 5

## Accomplishments

- Added shared ingest models and the `empty_raw` error contract for Phase 2 services.
- Implemented supported-file discovery with HTML text normalization and explicit source previews.
- Added deterministic template suggestion logic plus tests for unsupported filtering and content-based boosts.

## Task Commits

Each task was committed atomically:

1. **Task 1: Add shared ingest source and suggestion models** - `ee583a0` (feat)
2. **Task 2: Implement supported-file discovery and normalization** - `deb228e` (feat)
3. **Task 3: Add heuristic template suggestion coverage** - `19049cf` (test)

## Files Created/Modified

- `src/polywiki/ingest/__init__.py` - Exports the new ingest discovery and suggestion API surface.
- `src/polywiki/ingest/models.py` - Defines `RawSource`, `TemplateCandidate`, `TemplateSuggestion`, and `EmptyRawError`.
- `src/polywiki/ingest/discovery.py` - Implements supported-file scanning and deterministic text normalization for markdown, text, and HTML inputs.
- `src/polywiki/ingest/suggestions.py` - Implements filename/content heuristic scoring constrained by allowed ingest types.
- `tests/test_ingest_discovery.py` - Verifies unsupported filtering, `empty_raw`, HTML normalization, and template suggestion behavior.

## Decisions Made

- Represented `empty_raw` as a first-class error object so the later CLI command can map it cleanly to a stable error envelope.
- Kept content scoring simple and inspectable by using explicit keyword tables rather than hidden statistical weights.

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

Plan `02-02` can now consume `RawSource` and `TemplateSuggestion` records to render preview markdown and frozen manifest entries.
The remaining work is batch writing, manifest emission, and CLI integration.

---
*Phase: 02-ingest-preview-compilation*
*Completed: 2026-04-15*
