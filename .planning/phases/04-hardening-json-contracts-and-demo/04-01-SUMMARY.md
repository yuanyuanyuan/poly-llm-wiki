---
phase: 04-hardening-json-contracts-and-demo
plan: 01
subsystem: json-contracts
tags: [json, cli, errors, envelopes, pytest]
requires:
  - phase: 03-validation-diff-and-safe-apply
    provides: primary CLI commands and validated manifest/apply services
provides:
  - Shared JSON emission and error-envelope handling for primary commands
  - Optional `details` support in the common error model
  - Regression tests covering stable JSON error behavior across command boundaries
affects: [phase-4, init, ingest, manifest, diff, confirm, abort]
tech-stack:
  added: []
  patterns: [shared-json-emission, exception-to-envelope-mapping, optional-error-details]
key-files:
  created: [src/polywiki/commands/common.py, tests/test_json_contracts.py]
  modified: [src/polywiki/config/models.py, src/polywiki/config/loader.py, src/polywiki/commands/init.py, src/polywiki/commands/ingest.py, src/polywiki/commands/manifest.py, src/polywiki/commands/diff.py, src/polywiki/commands/confirm.py, src/polywiki/commands/abort.py, src/polywiki/apply/service.py, src/polywiki/manifest/service.py, src/polywiki/manifest/models.py, src/polywiki/manifest/__init__.py]
key-decisions:
  - "Keep command-specific success statuses intact while standardizing error serialization through one shared envelope."
  - "Promote `details` into the shared error model so manifest/apply failures can expose structured diagnostics consistently."
patterns-established:
  - "Primary commands resolve project roots and rules through shared helpers instead of duplicating ad hoc JSON branches."
  - "Empty `details` are omitted from JSON output, while manifest validation details remain available when present."
requirements-completed: [RULE-03]
duration: 12 min
completed: 2026-04-15T12:54:07Z
---

# Phase 4 Plan 01: JSON Contract Summary

**Standardized primary-command JSON emission without changing command-specific success payloads**

## Performance

- **Duration:** 12 min
- **Started:** 2026-04-15T12:42:00Z
- **Completed:** 2026-04-15T12:54:07Z
- **Tasks:** 3
- **Files modified:** 15

## Accomplishments

- Added `src/polywiki/commands/common.py` to centralize JSON emission, error-envelope construction, project-root resolution, and `AGENTS.md` loading.
- Unified the shared error model so optional `details` work across manifest/apply/config failures instead of only inside manifest-specific code.
- Refactored `init`, `ingest`, `manifest`, `diff`, `confirm`, and `abort` to emit stable JSON errors through the same path.
- Added JSON contract regression coverage for malformed global rules, invalid manifests, AGENTS schema failures, confirm-time manifest errors, and missing preview batches.

## Task Commits

Each task was committed atomically:

1. **Task 1: Add shared JSON/error helpers and refactor primary commands** - `dfa161f` (feat)
2. **Task 2: Add JSON contract regressions** - `b868718` (test)

## Files Created/Modified

- `src/polywiki/commands/common.py` - Shared JSON emitters, error-envelope mapping, and project/rules helpers.
- `src/polywiki/config/models.py` - Adds optional shared `details` support to the common error envelope.
- `src/polywiki/config/loader.py` - Normalizes malformed global/project rule files into stable YAML-related command errors.
- `src/polywiki/commands/init.py` - Uses shared JSON/error emitters for `init`.
- `src/polywiki/commands/ingest.py` - Routes errors through the shared envelope path.
- `src/polywiki/commands/manifest.py` - Preserves manifest error persistence while standardizing CLI JSON emission.
- `src/polywiki/commands/diff.py` - Removes manifest-specific JSON branching in favor of the shared command helper.
- `src/polywiki/commands/confirm.py` - Emits normalized JSON failures and preserves manifest detail payloads when validation blocks confirm.
- `src/polywiki/commands/abort.py` - Shares the same JSON error path as the other primary commands.
- `src/polywiki/apply/service.py` - Preserves structured details when manifest validation errors surface through confirm.
- `src/polywiki/manifest/service.py` - Reuses the shared error envelope for persisted `manifest_errors.json`.
- `tests/test_json_contracts.py` - Verifies stable JSON envelopes and optional `details` behavior.

## Decisions Made

- Left success `status` values domain-specific (`preview_ready`, `manifest_ready`, `applied`, etc.) to stay aligned with the design doc instead of wrapping everything in a generic `ok/data` envelope.
- Kept `agents_validation_error` as a stable schema-level error while mapping loader parse/schema failures for global rules to `yaml_parse_error`.

## Deviations from Plan

None - plan executed as intended.

## Issues Encountered

- JSON contract tests that override `HOME` needed an expanded `PYTHONPATH` so user-site Python packages like `typer` remained importable during subprocess runs.
- Confirm JSON regression needed a temp Git repo because `confirm` correctly assumes a Git-backed project in v1.0.

## User Setup Required

None.

## Next Phase Readiness

Plan `04-02` can now focus on broader happy-path, recovery, and concurrent-preview coverage without re-litigating command JSON shapes.

---
*Phase: 04-hardening-json-contracts-and-demo*
*Completed: 2026-04-15*
