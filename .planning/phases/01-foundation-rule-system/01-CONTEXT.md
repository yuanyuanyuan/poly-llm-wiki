# Phase 1: Foundation & Rule System - Context

**Gathered:** 2026-04-15
**Status:** Ready for planning

<domain>
## Phase Boundary

Establish the initial PolyWiki CLI skeleton, project bootstrap flow, and rule/config loading layer that every later phase depends on. This phase defines the runtime, package seams, init scaffold, and rule-merging behavior, but it does not yet implement ingest, manifest validation, diff, confirm, or abort flows.

</domain>

<decisions>
## Implementation Decisions

### Runtime & CLI Architecture
- **D-01:** Build the MVP on Python 3.12+ with a Typer-based multi-command CLI and a `src/polywiki/` package layout.
- **D-02:** Use Pydantic models for schema-boundary validation and keep Rich limited to human-oriented output while `--json` responses bypass presentation layers.

### Rule & Configuration Model
- **D-03:** Treat PolyWiki project `AGENTS.md` as a YAML-first data contract that matches the frozen MVP schema; parse it with strict validation rather than best-effort inference.
- **D-04:** Load defaults from `~/.polywiki/global/` and apply project overrides with shallow replacement only; deep merge is explicitly out of scope for the MVP.

### Project Scaffold Shape
- **D-05:** `polywiki init` should create a minimal but ready-to-use scaffold with `raw/`, `wiki/`, `.polywiki/preview/`, `schema/templates/`, and a root `AGENTS.md`.
- **D-06:** Seed project-local templates during init so users can override them explicitly inside `schema/templates/` instead of depending on hidden global state.

### Foundation Quality Bar
- **D-07:** Lock the success/error JSON envelope conventions for initialization and config-loading commands during Phase 1 instead of retrofitting them later.
- **D-08:** Add Phase 1 unit coverage for schema parsing, config layering, and scaffold generation now; defer broader end-to-end Git recovery tests to the hardening phase.

### the agent's Discretion
- Internal module and file naming beneath `src/polywiki/`
- Whether Rich helpers live in dedicated presentation modules or near command handlers
- Exact class names for config and schema models, as long as external contracts stay stable

</decisions>

<specifics>
## Specific Ideas

- Keep generated files boring, inspectable, and easy to edit from terminal-first environments.
- Treat the CLI as dual-mode from the start: predictable human output plus stable machine-readable `--json`.
- Favor explicit local overrides over clever implicit behavior in the project scaffold.

</specifics>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Product definition
- `.planning/PROJECT.md` — product promise, constraints, and non-negotiable safety model
- `.planning/REQUIREMENTS.md` — Phase 1 requirements for init, rule loading, and project setup
- `.planning/ROADMAP.md` — phase goal, success criteria, and canonical refs already attached to Phase 1

### Research inputs
- `.planning/research/STACK.md` — recommended CLI/runtime stack for the MVP
- `.planning/research/SUMMARY.md` — condensed rationale, build order, and key risks

### Source design
- `/home/stark/.gstack/projects/projects/root-auto-optimize-20260414-1040-design-20260415-123234.zh.md` — frozen design doc and MVP contract for schemas, commands, and safety behavior

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- No product code exists yet; this phase creates the reusable CLI, schema, and config foundation for later phases.

### Established Patterns
- Current repo orchestration already centers `.planning/` artifacts and a root `AGENTS.md`; implementation work should keep repo-level agent instructions separate from product-generated `AGENTS.md` fixtures and examples.
- Workspace shell usage follows the `rtk` wrapper, but the PolyWiki product itself should expose plain user-facing CLI commands such as `polywiki init`.

### Integration Points
- Phase 1 code becomes the seam that later ingest, manifest, diff, confirm, and abort commands plug into.
- The package should establish clear boundaries for command registration, config/rule loading, and shared models so later phases do not need to refactor the entrypoint.

</code_context>

<deferred>
## Deferred Ideas

- Ingest heuristics, preview writing, and manifest generation belong to Phase 2.
- Manifest normalization, diff rendering, confirm, and rollback belong to Phase 3.
- Query, undo helpers, MCP integration, editor plugins, and release automation remain future-phase work.

</deferred>

---
*Phase: 01-foundation-rule-system*
*Context gathered: 2026-04-15*
