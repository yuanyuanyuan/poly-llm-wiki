# Requirements: PolyWiki

**Defined:** 2026-04-15
**Core Value:** An agent can compile notes into a plain-markdown preview that a human can inspect and explicitly approve before anything reaches the canonical wiki.

## v1 Requirements

### Project Setup

- [x] **INIT-01**: Operator can run `polywiki init <project>` to scaffold a project with `AGENTS.md`, `raw/`, `wiki/`, `.polywiki/`, and template directories.
- [x] **INIT-02**: Operator can complete a guided init wizard that writes the frozen `AGENTS.md` MVP fields and project template overrides.
- [x] **INIT-03**: Operator can inherit defaults from `~/.polywiki/global/` and override them per project without deep-merge surprises.

### Ingest

- [x] **INGT-01**: Operator can run `polywiki ingest <path>` on a file or directory containing `.md`, `.txt`, or `.html` inputs.
- [x] **INGT-02**: System ignores unsupported inputs during ingest and returns `empty_raw` when no supported content is found.
- [x] **INGT-03**: System suggests a template per input using filename and first-10-line heuristics, and exposes the suggestion in machine-readable output.
- [x] **INGT-04**: Every ingest run creates a fresh UUID batch and never mutates an older preview batch.

### Preview & Manifest

- [x] **PREV-01**: System materializes `.polywiki/preview/<batch-id>/wiki/` as ordinary markdown files that humans and AI CLIs can edit directly.
- [x] **PREV-02**: System emits `.polywiki/preview/<batch-id>/manifest.json` with the frozen `version`, `batch_id`, `source_path`, `changes`, and `warnings` contract.
- [x] **PREV-03**: `polywiki manifest <batch-id>` validates schema, infers missing `title` and `is_new`, and normalizes mismatched `create` vs `update`.
- [x] **PREV-04**: Manifest validation warns on missing required sections or banned terms without blocking when the schema defines them as warnings.
- [x] **PREV-05**: Manifest validation fails fast for missing required fields, duplicate paths, invalid `wiki/` targets, or deletion of non-existent files.

### Review & Apply

- [x] **CONF-01**: Operator can run `polywiki diff <batch-id>` to inspect preview-versus-wiki deltas in text or `--json`.
- [x] **CONF-02**: `polywiki confirm <batch-id>` refuses to run when `wiki/` has uncommitted Git changes.
- [x] **CONF-03**: `polywiki confirm <batch-id>` copies preview content into `wiki/`, regenerates or merges `wiki/index.md`, stages changes, and creates a `[polywiki]` Git commit on success.
- [x] **CONF-04**: If copy succeeds but commit fails, the system auto-runs rollback logic that restores `wiki/` to a clean state before returning an error.
- [x] **CONF-05**: Operator can run `polywiki abort <batch-id>` to discard a preview and restore `wiki/` when needed.
- [x] **CONF-06**: Multiple preview batches can coexist, and operators can later clean orphaned previews older than the documented policy threshold.

### Rules & Output

- [x] **RULE-01**: Project rules live in a structured `AGENTS.md` YAML file that matches the frozen MVP schema.
- [x] **RULE-02**: Template validation checks required H2 sections defined by the chosen template key.
- [x] **RULE-03**: All primary commands (`init`, `ingest`, `manifest`, `diff`, `confirm`, `abort`) support stable `--json` success and error envelopes.

### Quality & Distribution

- [x] **QUAL-01**: The test suite covers manifest validation, template matching, init wizard output, confirm/abort recovery, and concurrent batch behavior.
- [x] **QUAL-02**: The repo ships source-based install docs and a scripted demo for terminal-first onboarding.

## v2 Requirements

### Query & Extensions

- **QUERY-01**: Operator can query the wiki via a dedicated `polywiki query <term>` command.
- **UNDO-01**: Operator can use a `polywiki undo` wrapper around safe Git revert flows.
- **DSL-01**: Project rules evolve from structured YAML into an executable DSL without breaking existing projects.
- **MCP-01**: PolyWiki exposes an MCP server for tool-driven integrations.
- **EDIT-01**: PolyWiki ships editor integrations after the CLI contract stabilizes.
- **DIST-01**: PolyWiki provides release automation and PyPI installation after v1.0 validates the workflow.

## Out of Scope

| Feature | Reason |
|---------|--------|
| Direct LLM API integration | Keep PolyWiki provider-agnostic and focused on compilation, not generation |
| Web / PDF / audio ingestion | External tools already own acquisition and extraction workflows |
| Binary content parsing | Not needed to prove the text-first compile loop |
| Non-Git repo support | Git is the MVP’s atomicity and rollback layer |
| Editor plugins | Defer until the CLI workflow is stable and validated |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| INIT-01 | Phase 1 | Complete |
| INIT-02 | Phase 1 | Complete |
| INIT-03 | Phase 1 | Complete |
| INGT-01 | Phase 2 | Complete |
| INGT-02 | Phase 2 | Complete |
| INGT-03 | Phase 2 | Complete |
| INGT-04 | Phase 2 | Complete |
| PREV-01 | Phase 2 | Complete |
| PREV-02 | Phase 2 | Complete |
| PREV-03 | Phase 3 | Complete |
| PREV-04 | Phase 3 | Complete |
| PREV-05 | Phase 3 | Complete |
| CONF-01 | Phase 3 | Complete |
| CONF-02 | Phase 3 | Complete |
| CONF-03 | Phase 3 | Complete |
| CONF-04 | Phase 3 | Complete |
| CONF-05 | Phase 3 | Complete |
| CONF-06 | Phase 4 | Complete |
| RULE-01 | Phase 1 | Complete |
| RULE-02 | Phase 3 | Complete |
| RULE-03 | Phase 4 | Complete |
| QUAL-01 | Phase 4 | Complete |
| QUAL-02 | Phase 4 | Complete |

**Audit follow-up:** Phase 5 closes the milestone audit blocker by backfilling missing `VERIFICATION.md` evidence for Phases 1-4. The traceability rows above remain mapped to their original implementation phases because the gap is missing verification artifacts, not missing functionality.

**Coverage:**
- v1 requirements: 23 total
- Mapped to phases: 23
- Unmapped: 0 ✓

---
*Requirements defined: 2026-04-15*
*Last updated: 2026-04-15 after adding Phase 5 audit gap closure*
