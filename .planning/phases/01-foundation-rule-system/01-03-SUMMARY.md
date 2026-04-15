---
phase: 01-foundation-rule-system
plan: 03
subsystem: rules
tags: [pydantic, yaml, templates, typer, pytest]
requires:
  - phase: 01-02
    provides: Init scaffold creation, runtime defaults loader, and JSON init envelopes
provides:
  - Strict `AGENTS.md` schema validation and rendering
  - Interactive init wizard backed by the same schema as runtime loading
  - Deterministic packaged/global/project template discovery
affects: [phase-1, init, rules, templates, ingest]
tech-stack:
  added: []
  patterns: [schema-driven-init, packaged-template-seeding, deterministic-template-precedence]
key-files:
  created: [src/polywiki/config/agents_rules.py, src/polywiki/templates/__init__.py, src/polywiki/templates/registry.py, src/polywiki/assets/templates/decision.md, src/polywiki/assets/templates/meeting.md, src/polywiki/assets/templates/note.md, tests/test_agents_schema.py, tests/test_template_registry.py]
  modified: [pyproject.toml, src/polywiki/scaffold.py, src/polywiki/commands/init.py]
key-decisions:
  - "Use one Pydantic `AgentsFile` model for both init-time generation and runtime validation so project rules never drift between write and read paths."
  - "Resolve templates with packaged → global → project precedence, then seed the project with the resolved defaults for explicit local customization."
patterns-established:
  - "`polywiki init` runs an interactive wizard for human use and uses the same schema defaults for `--json` automation."
  - "Template lookups remain file-based and deterministic, with no hidden deep merges or synthesized hybrid templates."
requirements-completed: [INIT-02, INIT-03, RULE-01]
duration: 6 min
completed: 2026-04-15T11:16:16Z
---

# Phase 1 Plan 03: Rules and Templates Summary

**Schema-driven project `AGENTS.md` generation with interactive init prompts and deterministic template override discovery**

## Performance

- **Duration:** 6 min
- **Started:** 2026-04-15T11:10:47Z
- **Completed:** 2026-04-15T11:16:16Z
- **Tasks:** 3
- **Files modified:** 11

## Accomplishments

- Added a strict frozen `AGENTS.md` schema with explicit YAML parse/validation errors and default template section metadata.
- Updated `polywiki init` to drive a guided schema wizard for human operators while keeping `--json` deterministic for automation.
- Added packaged templates plus deterministic packaged/global/project discovery and seeding behavior, covered by focused tests.

## Task Commits

Implementation landed in two focused commits:

1. **Task 1 + Task 2: Encode the schema and add deterministic template discovery** - `1712a5e` (feat)
2. **Task 3: Add schema and template registry coverage** - `e27a63f` (test)

## Files Created/Modified

- `src/polywiki/config/agents_rules.py` - Defines the frozen `AGENTS.md` schema, defaults, renderer, and validation loader.
- `src/polywiki/commands/init.py` - Adds the guided init wizard and seeds project templates after scaffold creation.
- `src/polywiki/scaffold.py` - Writes project `AGENTS.md` files from the authoritative schema model.
- `src/polywiki/templates/registry.py` - Resolves template files with packaged → global → project precedence and seeds project copies.
- `src/polywiki/assets/templates/decision.md` - Packaged default decision template.
- `src/polywiki/assets/templates/meeting.md` - Packaged default meeting template.
- `src/polywiki/assets/templates/note.md` - Packaged default note template.
- `pyproject.toml` - Includes packaged markdown templates in source distributions and wheels.
- `tests/test_agents_schema.py` - Covers valid files, missing fields, invalid enums, and init-generated schema output.
- `tests/test_template_registry.py` - Covers packaged discovery, global override precedence, project override precedence, and template seeding.

## Decisions Made

- Treated the project `AGENTS.md` file as YAML-only content inside a markdown-named file to match the frozen MVP contract while keeping parsing strict and simple.
- Seeded copied project templates from the resolved defaults so operators can edit local files directly without relying on hidden global state later.

## Deviations from Plan

None - plan executed as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

Phase 2 can now rely on validated project rules, seeded template files, and stable init output for ingest planning.
Future ingest work can treat template discovery and required-section metadata as trusted inputs instead of re-deriving them ad hoc.

---
*Phase: 01-foundation-rule-system*
*Completed: 2026-04-15*
