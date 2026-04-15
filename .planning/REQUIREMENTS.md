# Requirements: PolyWiki

**Defined:** 2026-04-15
**Core Value:** An agent can compile notes into a plain-markdown preview that a human can inspect and explicitly approve before anything reaches the canonical wiki.

## v1 Requirements

### Project Setup

- [x] **INIT-01**: Operator can run `polywiki init <project>` to scaffold a project with `AGENTS.md`, `raw/`, `wiki/`, `.polywiki/`, and template directories.
- [x] **INIT-02**: Operator can complete a guided init wizard that writes the frozen `AGENTS.md` MVP fields and project template overrides.
- [x] **INIT-03**: Operator can inherit defaults from `~/.polywiki/global/` and override them per project without deep-merge surprises.

### Ingest

- [ ] **INGT-01**: Operator can run `polywiki ingest <path> --project <name>` on a file or directory containing `.md`, `.txt`, or `.html` inputs.
- [ ] **INGT-02**: System ignores unsupported inputs during ingest and returns `empty_raw` when no supported content is found.
- [ ] **INGT-03**: System suggests a template per input using filename and first-10-line heuristics, and exposes the suggestion in machine-readable output.
- [ ] **INGT-04**: Every ingest run creates a fresh UUID batch and never mutates an older preview batch.

### Preview & Manifest

- [ ] **PREV-01**: System materializes `.polywiki/preview/<batch-id>/wiki/` as ordinary markdown files that humans and AI CLIs can edit directly.
- [ ] **PREV-02**: System emits `.polywiki/preview/<batch-id>/manifest.json` with the frozen `version`, `batch_id`, `source_path`, `changes`, and `warnings` contract.
- [ ] **PREV-03**: `polywiki manifest <batch-id>` validates schema, infers missing `title` and `is_new`, and normalizes mismatched `create` vs `update`.
- [ ] **PREV-04**: Manifest validation warns on missing required sections or banned terms without blocking when the schema defines them as warnings.
- [ ] **PREV-05**: Manifest validation fails fast for missing required fields, duplicate paths, invalid `wiki/` targets, or deletion of non-existent files.

### Review & Apply

- [ ] **CONF-01**: Operator can run `polywiki diff <batch-id>` to inspect preview-versus-wiki deltas in text or `--json`.
- [ ] **CONF-02**: `polywiki confirm <batch-id>` refuses to run when `wiki/` has uncommitted Git changes.
- [ ] **CONF-03**: `polywiki confirm <batch-id>` copies preview content into `wiki/`, regenerates or merges `wiki/index.md`, stages changes, and creates a `[polywiki]` Git commit on success.
- [ ] **CONF-04**: If copy succeeds but commit fails, the system auto-runs rollback logic that restores `wiki/` to a clean state before returning an error.
- [ ] **CONF-05**: Operator can run `polywiki abort <batch-id>` to discard a preview and restore `wiki/` when needed.
- [ ] **CONF-06**: Multiple preview batches can coexist, and operators can later clean orphaned previews older than the documented policy threshold.

### Rules & Output

- [x] **RULE-01**: Project rules live in a structured `AGENTS.md` YAML file that matches the frozen MVP schema.
- [ ] **RULE-02**: Template validation checks required H2 sections defined by the chosen template key.
- [ ] **RULE-03**: All primary commands (`init`, `ingest`, `manifest`, `diff`, `confirm`, `abort`) support stable `--json` success and error envelopes.

### Quality & Distribution

- [ ] **QUAL-01**: The test suite covers manifest validation, template matching, init wizard output, confirm/abort recovery, and concurrent batch behavior.
- [ ] **QUAL-02**: The repo ships source-based install docs and a scripted demo for terminal-first onboarding.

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
| INGT-01 | Phase 2 | Pending |
| INGT-02 | Phase 2 | Pending |
| INGT-03 | Phase 2 | Pending |
| INGT-04 | Phase 2 | Pending |
| PREV-01 | Phase 2 | Pending |
| PREV-02 | Phase 2 | Pending |
| PREV-03 | Phase 3 | Pending |
| PREV-04 | Phase 3 | Pending |
| PREV-05 | Phase 3 | Pending |
| CONF-01 | Phase 3 | Pending |
| CONF-02 | Phase 3 | Pending |
| CONF-03 | Phase 3 | Pending |
| CONF-04 | Phase 3 | Pending |
| CONF-05 | Phase 3 | Pending |
| CONF-06 | Phase 4 | Pending |
| RULE-01 | Phase 1 | Complete |
| RULE-02 | Phase 3 | Pending |
| RULE-03 | Phase 4 | Pending |
| QUAL-01 | Phase 4 | Pending |
| QUAL-02 | Phase 4 | Pending |

**Coverage:**
- v1 requirements: 23 total
- Mapped to phases: 23
- Unmapped: 0 ✓

---
*Requirements defined: 2026-04-15*
*Last updated: 2026-04-15 after Phase 1 completion*
