# Phase 3: Validation, Diff, and Safe Apply - Context

**Gathered:** 2026-04-15
**Status:** Ready for planning

<domain>
## Phase Boundary

Build the manifest validation pipeline plus the review/apply commands that turn a preview batch into canonical `wiki/` changes safely. This phase owns schema validation, warning/error generation, preview-vs-wiki diffs, `index.md` merge/regeneration, dirty-worktree guards, confirm rollback, and abort cleanup. It does not yet cover orphan preview cleanup, full JSON contract standardization across every command, or broader hardening/demo work.

</domain>

<decisions>
## Implementation Decisions

### Manifest Validation Contract
- **D-01:** `polywiki manifest <batch-id>` validates `draft_manifest.json` when present, otherwise falls back to the batch `manifest.json` emitted in Phase 2 so existing preview batches remain usable.
- **D-02:** Validation synchronizes non-delete `changes[].content` from the current preview file under `.polywiki/preview/<batch-id>/wiki/` when that file exists, ensuring manual preview edits are reflected before diff/confirm.
- **D-03:** Missing required root/change fields, invalid `version`, duplicate paths, non-`wiki/` targets, and deleting a non-existent wiki file fail with `manifest_validation_error`; unknown templates fail with `template_missing`.
- **D-04:** Missing template sections, banned terms, and normalized `create`/`update` mismatches are warnings, not blocking errors, and must be emitted with stable codes.

### Diff & Review Behavior
- **D-05:** `polywiki diff <batch-id>` compares the validated batch against the current project `wiki/` tree: creates show full additions, updates show unified diffs, and deletes show removal hunks.
- **D-06:** Diff generation uses the normalized manifest actions instead of raw directory traversal alone so delete operations remain visible even when preview files are absent.

### Confirm & Index Safety
- **D-07:** `polywiki confirm <batch-id>` hard-blocks when `wiki/` has uncommitted Git changes, then applies the validated batch only after that safety check passes.
- **D-08:** Confirm copies preview-backed content into `wiki/`, applies deletes, then regenerates or merges `wiki/index.md` using the hybrid rules frozen in the design doc.
- **D-09:** If staging or commit fails after file writes begin, PolyWiki must restore `wiki/` to a clean HEAD-aligned state before returning `git_commit_failed`.

### Abort & Quality Bar
- **D-10:** `polywiki abort <batch-id>` deletes the preview batch and restores `wiki/` to Git HEAD when the working tree is dirty, including untracked files created during failed confirm attempts.
- **D-11:** Phase 3 tests must cover temp-repo Git integration paths, not only pure unit validation, because safety behavior is a first-class product requirement.

### the agent's Discretion
- Internal file/package names for manifest and apply helpers
- Exact diff JSON shape, as long as it stays stable within this phase's commands
- Commit subject/body wording beyond the required `[polywiki]` prefix and index notes

</decisions>

<specifics>
## Specific Ideas

- Keep preview markdown as the editable workspace truth; manifest validation should align metadata to current preview contents instead of drifting from what humans review.
- Keep Git operations isolated behind a thin adapter so dirty checks, staging, restore, and commit behavior remain auditable.
- Prefer deterministic index regeneration rules over clever merging heuristics — correctness and explainability matter more than preserving every formatting nuance.

</specifics>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Product scope
- `.planning/PROJECT.md` — core product promise, Git safety model, and local-first constraints
- `.planning/REQUIREMENTS.md` — Phase 3 requirements `PREV-03`, `PREV-04`, `PREV-05`, `CONF-01`, `CONF-02`, `CONF-03`, `CONF-04`, `CONF-05`, and `RULE-02`
- `.planning/ROADMAP.md` — Phase 3 goal, success criteria, and execution order

### Prior phase decisions
- `.planning/phases/02-ingest-preview-compilation/02-CONTEXT.md` — preview batch shape, immutable batch rules, and Phase 2 contracts
- `.planning/phases/02-ingest-preview-compilation/02-RESEARCH.md` — proposal-first preview pipeline and service/CLI split
- `.planning/phases/01-foundation-rule-system/01-CONTEXT.md` — command/output conventions and config boundaries

### Frozen design contract
- `/home/stark/.gstack/projects/projects/root-auto-optimize-20260414-1040-design-20260415-123234.zh.md` — authoritative design doc for manifest validation, index merge rules, diff semantics, confirm/abort safety, and error codes

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `src/polywiki/ingest/manifest.py` and `src/polywiki/ingest/models.py` — existing manifest/change models and preview batch result contracts
- `src/polywiki/ingest/preview.py` — batch-root path conventions and proposal-driven preview content
- `src/polywiki/config/agents_rules.py` — template requirements, banned terms, link style, and project rule schema
- `src/polywiki/config/models.py` — shared `ErrorEnvelope` conventions for command failures
- `src/polywiki/commands/init.py` and `src/polywiki/commands/ingest.py` — thin command orchestration plus dual human/JSON output patterns

### Established Patterns
- Commands stay thin; file/Git/business logic belongs in regular modules outside the CLI layer.
- Pydantic-backed models remain the validation boundary for stable contracts.
- Preview batches are immutable directories; Phase 3 must work with the existing batch layout instead of redesigning it.

### Integration Points
- Add `manifest`, `diff`, `confirm`, and `abort` commands to the root Typer app beside `init` and `ingest`.
- Read project rules from the existing `AGENTS.md` loader, not ad hoc YAML parsing inside Phase 3 commands.
- Reuse the Phase 2 batch directory shape `.polywiki/preview/<batch-id>/wiki/` and update `manifest.json` in place only after successful validation.

</code_context>

<deferred>
## Deferred Ideas

- Orphan preview cleanup and retention policies belong to Phase 4.
- Full cross-command JSON envelope standardization belongs to Phase 4 even though Phase 3 may introduce more machine-readable outputs.
- Cross-batch overwrite detection and richer conflict warnings remain out of scope for v1.0.

</deferred>

---
*Phase: 03-validation-diff-and-safe-apply*
*Context gathered: 2026-04-15*
