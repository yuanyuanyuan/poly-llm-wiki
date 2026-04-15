---
phase: 03-validation-diff-and-safe-apply
verified: 2026-04-15T13:36:12Z
status: passed
score: 3/3 must-haves verified
---

# Phase 3: Validation, Diff, and Safe Apply Verification Report

**Phase Goal:** Validate manifest contracts, show review diffs, and apply approved preview content into `wiki/` with rollback-safe Git behavior.
**Verified:** 2026-04-15T13:36:12Z
**Status:** passed

## Goal Achievement

### Observable Truths

| # | Truth | Status | Evidence |
|---|-------|--------|----------|
| 1 | Invalid manifests fail with explicit errors while warning-only issues remain actionable. | ✓ VERIFIED | `tests/test_manifest.py` covers schema validation, warning handling, and blocking manifest failures; `src/polywiki/manifest/service.py` and `src/polywiki/commands/manifest.py` implement the normalization and error path. |
| 2 | Operator can inspect preview-versus-wiki diffs and confirm only when the repo state is safe. | ✓ VERIFIED | `tests/test_diff_cli.py` verifies diff output and index warnings; `tests/test_confirm_cli.py` verifies dirty-worktree blocking; `src/polywiki/apply/diffing.py`, `src/polywiki/apply/indexing.py`, `src/polywiki/apply/git.py`, and `src/polywiki/commands/confirm.py` provide the review and safety path. |
| 3 | Confirm updates `wiki/`, maintains `index.md`, and restores a clean state when commit paths fail. | ✓ VERIFIED | `tests/test_confirm_cli.py` proves success and rollback behavior; `tests/test_abort_cli.py` covers cleanup recovery; the shipped demo in `scripts/demo.sh` executes `manifest` → `diff` → `confirm` successfully in a temp repo. |

**Score:** 3/3 truths verified

### Required Artifacts

| Artifact | Expected | Status | Details |
|----------|----------|--------|---------|
| `src/polywiki/manifest/service.py` | Manifest validation and normalization pipeline | ✓ EXISTS + SUBSTANTIVE | Validates the preview contract, normalizes entries, and emits actionable warning/error diagnostics. |
| `src/polywiki/commands/manifest.py` | Manifest CLI command | ✓ EXISTS + SUBSTANTIVE | Exposes validation results in human and machine-readable forms. |
| `src/polywiki/apply/diffing.py` | Preview-vs-wiki diff engine | ✓ EXISTS + SUBSTANTIVE | Builds structured change reports and renders unified diff output. |
| `src/polywiki/apply/indexing.py` | Deterministic index helpers | ✓ EXISTS + SUBSTANTIVE | Regenerates and merges `wiki/index.md` content and warnings deterministically. |
| `src/polywiki/apply/service.py` | Confirm and abort lifecycle service | ✓ EXISTS + SUBSTANTIVE | Applies validated batches, snapshots/restores `wiki/`, and handles abort cleanup. |
| `src/polywiki/apply/git.py` | Git safety and rollback adapter | ✓ EXISTS + SUBSTANTIVE | Wraps dirty checks, staging, commits, and restore helpers used by confirm/abort. |
| `src/polywiki/commands/diff.py` | Review command | ✓ EXISTS + SUBSTANTIVE | Exposes text and `--json` diff output on top of the validated manifest. |
| `src/polywiki/commands/confirm.py` | Safe apply command | ✓ EXISTS + SUBSTANTIVE | Blocks dirty repos, applies changes, writes `index.md`, and creates the `[polywiki]` commit. |
| `src/polywiki/commands/abort.py` | Recovery command | ✓ EXISTS + SUBSTANTIVE | Deletes preview batches and restores `wiki/` state when needed. |

**Artifacts:** 9/9 verified

### Key Link Verification

| From | To | Via | Status | Details |
|------|----|-----|--------|---------|
| `src/polywiki/commands/manifest.py` | `src/polywiki/manifest/service.py` | Validated manifest pipeline | ✓ WIRED | `tests/test_manifest.py` shows CLI validation and the normalization/error behaviors running through the shared service. |
| `src/polywiki/commands/diff.py` | `src/polywiki/apply/diffing.py` and `src/polywiki/apply/indexing.py` | Validated batch diff rendering | ✓ WIRED | `tests/test_diff_cli.py` proves diff reporting and index warnings are emitted from the apply-layer helpers. |
| `src/polywiki/commands/confirm.py` and `src/polywiki/commands/abort.py` | `src/polywiki/apply/service.py` and `src/polywiki/apply/git.py` | Safe apply, rollback, and cleanup | ✓ WIRED | `tests/test_confirm_cli.py`, `tests/test_abort_cli.py`, and the successful `scripts/demo.sh` run confirm Git-backed safety is active end to end. |

**Wiring:** 3/3 connections verified

## Requirements Coverage

| Requirement | Source Plan | Description | Status | Evidence |
|-------------|-------------|-------------|--------|----------|
| `PREV-03` | `03-01` | `polywiki manifest <batch-id>` validates schema, infers missing `title` and `is_new`, and normalizes mismatched `create` vs `update`. | ✓ SATISFIED | `tests/test_manifest.py`; `src/polywiki/manifest/service.py`; `.planning/phases/03-validation-diff-and-safe-apply/03-01-SUMMARY.md`. |
| `PREV-04` | `03-01` | Manifest validation warns on missing required sections or banned terms without blocking when the schema defines them as warnings. | ✓ SATISFIED | `tests/test_manifest.py`; `src/polywiki/manifest/service.py`; demo manifest output in `scripts/demo.sh`. |
| `PREV-05` | `03-01` | Manifest validation fails fast for missing required fields, duplicate paths, invalid `wiki/` targets, or deletion of non-existent files. | ✓ SATISFIED | `tests/test_manifest.py`; `src/polywiki/commands/manifest.py`; `.planning/phases/03-validation-diff-and-safe-apply/03-01-SUMMARY.md`. |
| `CONF-01` | `03-02` | Operator can run `polywiki diff <batch-id>` to inspect preview-versus-wiki deltas in text or `--json`. | ✓ SATISFIED | `tests/test_diff_cli.py`; `src/polywiki/commands/diff.py`; `.planning/phases/03-validation-diff-and-safe-apply/03-02-SUMMARY.md`. |
| `CONF-02` | `03-03` | `polywiki confirm <batch-id>` refuses to run when `wiki/` has uncommitted Git changes. | ✓ SATISFIED | `tests/test_confirm_cli.py`; `src/polywiki/apply/git.py`; `src/polywiki/commands/confirm.py`. |
| `CONF-03` | `03-03` | `polywiki confirm <batch-id>` copies preview content into `wiki/`, regenerates or merges `wiki/index.md`, stages changes, and creates a `[polywiki]` Git commit on success. | ✓ SATISFIED | `tests/test_confirm_cli.py`; `scripts/demo.sh`; `src/polywiki/apply/service.py`; `.planning/phases/03-validation-diff-and-safe-apply/03-03-SUMMARY.md`. |
| `CONF-04` | `03-03` | If copy succeeds but commit fails, the system auto-runs rollback logic that restores `wiki/` to a clean state before returning an error. | ✓ SATISFIED | `tests/test_confirm_cli.py`; `src/polywiki/apply/service.py`; `src/polywiki/apply/git.py`. |
| `CONF-05` | `03-04` | Operator can run `polywiki abort <batch-id>` to discard a preview and restore `wiki/` when needed. | ✓ SATISFIED | `tests/test_abort_cli.py`; `src/polywiki/commands/abort.py`; `.planning/phases/03-validation-diff-and-safe-apply/03-04-SUMMARY.md`. |
| `RULE-02` | `03-01` | Template validation checks required H2 sections defined by the chosen template key. | ✓ SATISFIED | `tests/test_manifest.py`; `src/polywiki/manifest/service.py`; `.planning/phases/03-validation-diff-and-safe-apply/03-01-SUMMARY.md`. |

**Coverage:** 9/9 requirements satisfied

## Anti-Patterns Found

None found during retrospective verification.

## Human Verification Required

None — all verifiable Phase 3 items were checked programmatically through code inspection, phase summaries, automated tests, and the shipped demo flow.

## Gaps Summary

**No gaps found.** Phase goal achieved. Ready to proceed.

## Verification Metadata

**Verification approach:** Goal-backward verification derived from `ROADMAP.md` success criteria
**Must-haves source:** `ROADMAP.md` success criteria plus Phase 3 summaries
**Automated checks:** 21 passed, 0 failed (shared Phase 3–4 verification suite)
**Human checks required:** 0
**Total verification time:** Retrospective backfill using local artifacts, apply-focused tests, and the demo confirm rerun

---
*Verified: 2026-04-15T13:36:12Z*
*Verifier: the agent*
