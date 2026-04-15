# Phase 2: Ingest Preview Compilation - Context

**Gathered:** 2026-04-15
**Status:** Ready for planning

<domain>
## Phase Boundary

Build the ingest pipeline that scans supported raw inputs, suggests a template with deterministic heuristics, and writes a fresh preview batch containing editable markdown plus a machine-readable manifest. This phase stops at preview generation and reporting; manifest validation, diffing, confirm, and rollback remain outside the boundary.

</domain>

<decisions>
## Implementation Decisions

### Input Discovery & Raw Contract
- **D-01:** `polywiki ingest` accepts either a file path or a directory path inside the current project and only processes `.md`, `.txt`, and `.html` files in the MVP.
- **D-02:** Unsupported files are ignored rather than treated as errors, and `empty_raw` is returned only when discovery finds zero supported inputs after filtering.

### Draft Shaping & Template Suggestion
- **D-03:** Treat each supported source file as one compilation unit in v1.0: one raw file produces one preview markdown draft and one manifest change entry.
- **D-04:** Template suggestion stays fully rule-based: filename keyword matches first, then first-10-line keyword boosts constrained by `AGENTS.md` `project.ingest_types`; no network calls or LLM inference belong in the ingest path.
- **D-05:** Generated preview markdown should use the chosen template’s required H2 scaffold, seed the first required section with normalized source text, and leave the remaining sections explicitly editable for human or AI refinement.
- **D-06:** HTML inputs should be converted into readable plain text for heuristic scoring and draft generation using lightweight deterministic extraction, not browser rendering or high-fidelity DOM preservation.

### Batch & Preview Shape
- **D-07:** Every ingest run creates a new UUIDv4 batch under `.polywiki/preview/<batch-id>/` and never mutates an earlier batch, even when the same source path is ingested repeatedly.
- **D-08:** Each batch must materialize ordinary markdown files under `.polywiki/preview/<batch-id>/wiki/` and write `manifest.json` at the batch root so humans and AI CLIs operate on the same artifact.

### Output Contract & Quality Bar
- **D-09:** `polywiki ingest --json` must return a stable preview report with `batch_id`, `status`, `preview_path`, `manifest_path`, `files_proposed`, `pages`, and `warnings`; human output stays concise and points to the generated batch.
- **D-10:** Phase 2 test coverage should lock supported-file discovery, template suggestion, immutable batch creation, manifest emission, and CLI JSON output now, while manifest repair/normalization warnings stay deferred to Phase 3.

### the agent's Discretion
- Exact internal module split for ingest services beneath `src/polywiki/ingest/`
- Wiki filename slug normalization, as long as output paths remain stable and start with `wiki/`
- Warning phrasing for ambiguous or low-confidence suggestions when the contract only requires structured warnings

</decisions>

<specifics>
## Specific Ideas

- Keep preview artifacts boring and inspectable: a human or AI CLI should be able to open the generated markdown and continue editing immediately.
- Preserve provider-agnostic behavior — ingest prepares compilation artifacts without depending on embedded LLM generation.
- Prefer deterministic, debuggable rules over clever extraction in the MVP, even if that means drafts look conservative.

</specifics>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Product scope
- `.planning/PROJECT.md` — core product promise, local-first constraints, and preview-as-workspace premise
- `.planning/REQUIREMENTS.md` — Phase 2 requirements `INGT-01`, `INGT-02`, `INGT-03`, `INGT-04`, `PREV-01`, and `PREV-02`
- `.planning/ROADMAP.md` — Phase 2 goal, success criteria, and execution order

### Foundation decisions
- `.planning/phases/01-foundation-rule-system/01-CONTEXT.md` — locked decisions for config loading, template precedence, and command output conventions
- `.planning/phases/01-foundation-rule-system/01-RESEARCH.md` — package/runtime patterns Phase 2 should extend instead of refactoring

### Frozen design contract
- `/home/stark/.gstack/projects/projects/root-auto-optimize-20260414-1040-design-20260415-123234.zh.md` — authoritative design doc for the ingest JSON contract, `manifest.json` schema, preview directory structure, and template-matching algorithm

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `src/polywiki/cli.py` and `src/polywiki/commands/init.py` — existing Typer command assembly plus dual human/JSON output pattern for new commands
- `src/polywiki/config/agents_rules.py` — validated project-rule schema with `project.ingest_types`, template requirements, and constraints
- `src/polywiki/templates/registry.py` — deterministic packaged/global/project template lookup that ingest should consume directly
- `src/polywiki/config/models.py` — shared envelope/result modeling pattern worth extending or mirroring for ingest responses

### Established Patterns
- Command handlers orchestrate services; filesystem and business logic stay in regular modules outside the CLI layer
- Schema-at-boundary validation is already the repo norm, so ingest inputs and outputs should be modeled explicitly
- Project-global overrides are shallow and deterministic; ingest should not invent deep merges or implicit template synthesis

### Integration Points
- Add an `ingest` command to the root Typer app alongside `init`
- Read project configuration from the Phase 1 loaders and schema models rather than re-parsing `AGENTS.md`
- Target the scaffolded `raw/`, `.polywiki/preview/`, and `wiki/` directory contract that Phase 1 already created

</code_context>

<deferred>
## Deferred Ideas

- Manifest validation, field inference, missing-section warnings, and `manifest_errors.json` belong to Phase 3.
- Diffing preview against `wiki/`, confirm/apply, abort, and Git rollback remain later-phase work.
- Multi-file clustering, conflict detection across batches, binary parsing, and LLM-assisted extraction remain out of scope for v1.0.

</deferred>

---
*Phase: 02-ingest-preview-compilation*
*Context gathered: 2026-04-15*
