# Roadmap: PolyWiki

## Overview

PolyWiki reaches v1.0 by first locking down project rules and scaffolding, then compiling raw notes into immutable preview batches, then making review/apply flows safe and reversible, and finally hardening the system with stable JSON contracts, tests, cleanup, and install/demo docs.

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3): Planned milestone work
- Decimal phases (2.1, 2.2): Urgent insertions (marked with INSERTED)

Decimal phases appear between their surrounding integers in numeric order.

- [x] **Phase 1: Foundation & Rule System** - Scaffold the CLI, frozen schemas, and project/global config loading. (completed 2026-04-15)
- [x] **Phase 2: Ingest Preview Compilation** - Turn supported raw inputs into immutable preview batches plus manifest output. (completed 2026-04-15)
- [x] **Phase 3: Validation, Diff, and Safe Apply** - Validate manifests and safely move reviewed preview content into `wiki/`. (completed 2026-04-15)
- [x] **Phase 4: Hardening, JSON Contracts, and Demo** - Finish reliability, cleanup, test coverage, and onboarding artifacts. (completed 2026-04-15)
- [x] **Phase 5: Verification Backfill & Audit Closure** - Backfill missing phase verification artifacts and re-run the milestone audit. (completed 2026-04-15)

## Phase Details

### Phase 1: Foundation & Rule System
**Goal**: Create the Python CLI skeleton, project bootstrap flow, and rule/config loading that all later commands depend on.
**Depends on**: Nothing (first phase)
**Requirements**: INIT-01, INIT-02, INIT-03, RULE-01
**UI hint**: no
**Canonical refs**: `.planning/PROJECT.md`, `.planning/REQUIREMENTS.md`, `/home/stark/.gstack/projects/projects/root-auto-optimize-20260414-1040-design-20260415-123234.zh.md`
**Success Criteria** (what must be TRUE):
  1. Operator can initialize a new PolyWiki project and see the expected directory scaffold and instruction file.
  2. Project-level rules load from `AGENTS.md` and override global defaults predictably.
  3. `polywiki init --json` returns a structured success payload without manual parsing.
**Plans**: 3/3 plans complete

Plans:
- [x] 01-01: Scaffold the Python package, Typer app, shared models, and command registry
- [x] 01-02: Implement the `init` wizard plus global/project config loading
- [x] 01-03: Implement frozen `AGENTS.md` schema parsing and template discovery

### Phase 2: Ingest Preview Compilation
**Goal**: Build the ingest pipeline that scans supported inputs, suggests templates, and writes immutable preview batches with editable markdown files.
**Depends on**: Phase 1
**Requirements**: INGT-01, INGT-02, INGT-03, INGT-04, PREV-01, PREV-02
**UI hint**: no
**Canonical refs**: `.planning/research/STACK.md`, `.planning/research/FEATURES.md`, `/home/stark/.gstack/projects/projects/root-auto-optimize-20260414-1040-design-20260415-123234.zh.md`
**Success Criteria** (what must be TRUE):
  1. Operator can ingest a file or directory of supported raw inputs and receive a new batch ID.
  2. Preview batches contain ordinary markdown files plus a machine-readable manifest contract.
  3. Template suggestions appear in human output and `--json` output for downstream agents.
**Plans**: 3/3 plans complete

Plans:
- [x] 02-01: Implement raw discovery and heuristic template suggestion
- [x] 02-02: Build preview batch writing and manifest assembly
- [x] 02-03: Add ingest command output contracts and immutable batch bookkeeping

### Phase 3: Validation, Diff, and Safe Apply
**Goal**: Validate manifest contracts, show review diffs, and apply approved preview content into `wiki/` with rollback-safe Git behavior.
**Depends on**: Phase 2
**Requirements**: PREV-03, PREV-04, PREV-05, CONF-01, CONF-02, CONF-03, CONF-04, CONF-05, RULE-02
**UI hint**: no
**Canonical refs**: `.planning/research/ARCHITECTURE.md`, `.planning/research/PITFALLS.md`, `/home/stark/.gstack/projects/projects/root-auto-optimize-20260414-1040-design-20260415-123234.zh.md`
**Success Criteria** (what must be TRUE):
  1. Invalid manifests fail with explicit errors while warning-only issues remain actionable.
  2. Operator can inspect preview-versus-wiki diffs and confirm only when the repo state is safe.
  3. Confirm updates `wiki/`, maintains `index.md`, and restores a clean state when commit paths fail.
**Plans**: 4/4 plans complete

Plans:
- [x] 03-01: Implement manifest validation and normalization pipeline
- [x] 03-02: Build diff rendering plus `index.md` merge/regeneration rules
- [x] 03-03: Implement confirm flow with dirty-worktree guard and Git commit integration
- [x] 03-04: Implement abort and rollback flows, including failure cleanup

### Phase 4: Hardening, JSON Contracts, and Demo
**Goal**: Standardize automation contracts, cover edge cases with tests, and document install/demo flows for daily use.
**Depends on**: Phase 3
**Requirements**: CONF-06, RULE-03, QUAL-01, QUAL-02
**UI hint**: no
**Canonical refs**: `.planning/research/SUMMARY.md`, `.planning/REQUIREMENTS.md`, `/home/stark/.gstack/projects/projects/root-auto-optimize-20260414-1040-design-20260415-123234.zh.md`
**Success Criteria** (what must be TRUE):
  1. Every primary command emits stable success and error envelopes in `--json` mode.
  2. Tests cover manifest validation, confirm/abort recovery, and concurrent preview behavior.
  3. A new user can source-install the repo and follow a terminal-first demo from raw notes to confirmed wiki changes.
**Plans**: 3/3 plans complete

Plans:
- [x] 04-01: Standardize shared JSON responses and error codes across commands
- [x] 04-02: Add unit and integration coverage for happy paths and recovery paths
- [x] 04-03: Write install docs, demo script, and orphan-preview cleanup tooling

### Phase 5: Verification Backfill & Audit Closure
**Goal**: Create the missing `VERIFICATION.md` artifacts for completed phases and close the milestone audit blocker without changing shipped v1.0 behavior.
**Depends on**: Phase 4
**Requirements**: Audit closure for Phase 1-4 verification evidence
**UI hint**: no
**Canonical refs**: `.planning/v1.0-MILESTONE-AUDIT.md`, `.planning/REQUIREMENTS.md`, `.planning/phases/*/*-SUMMARY.md`, `/home/stark/.gstack/projects/projects/root-auto-optimize-20260414-1040-design-20260415-123234.zh.md`
**Gap Closure**: Closes gaps from audit
**Success Criteria** (what must be TRUE):
  1. Phase directories `01` through `04` each contain a formal `*-VERIFICATION.md` artifact with requirement coverage and evidence.
  2. Existing automated and demo evidence are captured into the verification reports instead of re-implementing shipped behavior.
  3. Re-running `/gsd-audit-milestone` no longer reports missing phase verification artifacts as blockers.
**Plans**: 1/1 plan complete

Plans:
- [x] 05-01: Backfill phase verification reports for Phases 1-4 and re-audit the milestone

## Progress

**Execution Order:**
Phases execute in numeric order: 1 → 2 → 3 → 4 → 5

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Foundation & Rule System | 3/3 | Complete | 2026-04-15 |
| 2. Ingest Preview Compilation | 3/3 | Complete | 2026-04-15 |
| 3. Validation, Diff, and Safe Apply | 4/4 | Complete | 2026-04-15 |
| 4. Hardening, JSON Contracts, and Demo | 3/3 | Complete | 2026-04-15 |
| 5. Verification Backfill & Audit Closure | 1/1 | Complete | 2026-04-15 |
