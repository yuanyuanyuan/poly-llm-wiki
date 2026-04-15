# Phase 4: Hardening, JSON Contracts, and Demo - Context

**Gathered:** 2026-04-15
**Status:** Ready for planning

<domain>
## Phase Boundary

Finish the v1.0 hardening pass after the core ingest/review/apply loop exists. This phase owns shared `--json` contract consistency, broader happy/recovery/concurrent-batch tests, orphan preview cleanup tooling, and source-install/demo documentation. It does not redesign Phase 3 safety behavior, add cross-batch conflict detection, or introduce packaging/distribution automation beyond source install docs.

</domain>

<decisions>
## Implementation Decisions

### JSON Contract & Error Handling
- **D-01:** Keep command-specific success payloads (`preview_ready`, `manifest_ready`, `diff_ready`, `applied`, `aborted`) while standardizing all `--json` errors through one shared envelope with optional `details`.
- **D-02:** Route command entrypoints through shared emit/mapping helpers so expected failures from config loading, manifest validation, Git safety, and missing preview batches never leak raw tracebacks in JSON mode.
- **D-03:** Preserve existing domain error codes where already established (`empty_raw`, `manifest_validation_error`, `template_missing`, `dirty_working_tree`, `preview_not_found`, `git_commit_failed`, `yaml_parse_error`) instead of inventing a brand-new registry late in v1.0.

### Test Coverage & Reliability
- **D-04:** Expand coverage with both focused contract regressions and temp-repo integration scenarios, especially multi-batch coexistence and recovery flows that mirror real operator behavior.
- **D-05:** Use targeted tests near the owning command/service modules rather than collapsing everything into one monolithic test file.

### Cleanup & Onboarding
- **D-06:** Implement `polywiki cleanup` as the first-class orphan preview cleanup tool, defaulting to the design doc's 30-day threshold while allowing operators to override the age when needed.
- **D-07:** Define orphan previews by preview-batch directory age, using filesystem modification time as the cleanup signal for v1.0.
- **D-08:** Ship a source-install README and runnable demo script that covers `init` → `ingest` → preview editing hint → `manifest`/`diff` → `confirm` from a clean temp repo.

### the agent's Discretion
- Shared helper/module naming for JSON emission and cleanup services
- Exact cleanup JSON response fields as long as deleted/retained preview counts are explicit
- Demo-script shell ergonomics as long as it stays terminal-first and source-installable

</decisions>

<specifics>
## Specific Ideas

- Promote the shared error envelope into a reusable core model instead of keeping manifest-specific and generic error payloads separate.
- Catch project-root discovery and rules-loading failures in the command layer so all primary commands behave consistently in headless automation.
- Keep cleanup deterministic and conservative: only delete preview directories older than the threshold, and report retained/deleted batches explicitly in JSON.
- Document the editable preview workspace clearly so the onboarding story reinforces the product's human-or-agent review model.

</specifics>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Product scope
- `.planning/PROJECT.md` — core product promise, headless CLI constraints, and Git-backed safety invariant
- `.planning/REQUIREMENTS.md` — Phase 4 requirements `CONF-06`, `RULE-03`, `QUAL-01`, and `QUAL-02`
- `.planning/ROADMAP.md` — Phase 4 goal, success criteria, and plan list
- `.planning/STATE.md` — current execution position and readiness state

### Prior phase decisions
- `.planning/phases/03-validation-diff-and-safe-apply/03-CONTEXT.md` — validated manifest/apply behavior and deferred cleanup/JSON work
- `.planning/phases/03-validation-diff-and-safe-apply/03-RESEARCH.md` — service boundaries and Git safety helpers already in place
- `.planning/phases/02-ingest-preview-compilation/02-CONTEXT.md` — immutable preview batch contract and batch layout expectations

### Frozen design contract
- `/home/stark/.gstack/projects/projects/root-auto-optimize-20260414-1040-design-20260415-123234.zh.md` — authoritative MVP rules for `--json` output, cleanup retention, testing scope, and source-install distribution

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `src/polywiki/config/models.py` — current success/error envelope models used by multiple commands
- `src/polywiki/commands/*.py` — thin command handlers that already separate CLI parsing from service behavior
- `src/polywiki/manifest/service.py` — validated manifest/error-detail path that can anchor shared JSON detail handling
- `src/polywiki/apply/service.py` and `src/polywiki/apply/git.py` — confirm/abort safety and Git-reset helpers to reuse in broader tests
- `tests/test_*` — existing split-by-feature pytest layout that already exercises temp Git repos

### Established Patterns
- Business logic belongs outside Typer command functions.
- Pydantic models define machine-readable contracts.
- Preview batches live under `.polywiki/preview/<batch-id>/` and are intentionally allowed to coexist.

### Integration Points
- Update `init`, `ingest`, `manifest`, `diff`, `confirm`, and `abort` to share the same JSON emission and error serialization path.
- Add a new `cleanup` command to the root CLI once the service behavior and tests are in place.
- Extend README/demo assets without introducing packaging or deployment machinery beyond source install guidance.

</code_context>

<deferred>
## Deferred Ideas

- Detecting or warning about overlapping target paths across multiple preview batches
- PyPI publishing, release automation, or binary packaging
- Auto cleanup on ingest or confirm instead of an explicit cleanup command

</deferred>

---
*Phase: 04-hardening-json-contracts-and-demo*
*Context gathered: 2026-04-15*
