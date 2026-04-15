# Phase 1: Foundation & Rule System - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-04-15
**Phase:** 1-Foundation & Rule System
**Areas discussed:** Runtime & CLI Architecture, Rule & Configuration Model, Project Scaffold Shape, Foundation Quality Bar

---

## Runtime & CLI Architecture

| Option | Description | Selected |
|--------|-------------|----------|
| Python + Typer (Recommended) | Python 3.12+, Typer command tree, `src/` package layout, Pydantic at schema boundaries | ✓ |
| Python + Click | Python CLI with a flatter command structure and lighter typing conventions | |
| Thin prototype scripts | Shell or single-file Python scripts first, formal CLI later | |

**User's choice:** `[auto]` Selected the recommended Python + Typer stack.
**Notes:** Locks the runtime and package seam early so later phases build on stable command and model boundaries.

---

## Rule & Configuration Model

| Option | Description | Selected |
|--------|-------------|----------|
| YAML `AGENTS.md` + shallow overrides (Recommended) | Keep project rules in frozen-schema `AGENTS.md`, load defaults from `~/.polywiki/global/`, use shallow replacement only | ✓ |
| Split rule files | Put schema, constraints, and templates in separate config files | |
| Alternate config format | Use TOML or JSON instead of YAML for the primary project contract | |

**User's choice:** `[auto]` Selected the recommended YAML contract with shallow overrides.
**Notes:** Matches the design doc, keeps the MVP simple, and avoids deep-merge ambiguity.

---

## Project Scaffold Shape

| Option | Description | Selected |
|--------|-------------|----------|
| Full editable scaffold (Recommended) | Create `raw/`, `wiki/`, `.polywiki/preview/`, `schema/templates/`, and root `AGENTS.md` during init | ✓ |
| Minimal scaffold | Create only the absolute minimum and add directories lazily on first use | |
| Global-template-only scaffold | Keep templates hidden in the global directory and do not copy local overrides initially | |

**User's choice:** `[auto]` Selected the recommended full editable scaffold.
**Notes:** Keeps the product transparent and easy to inspect/edit in terminal-first workflows.

---

## Foundation Quality Bar

| Option | Description | Selected |
|--------|-------------|----------|
| JSON contract + unit tests now (Recommended) | Lock init/config JSON envelopes in Phase 1 and add focused unit tests now | ✓ |
| Defer polish | Build scaffolding first, add JSON consistency and tests in later phases | |
| Prototype-first | Skip serious test or contract work until the end-to-end workflow exists | |

**User's choice:** `[auto]` Selected the recommended early contract-and-test baseline.
**Notes:** Gives later phases a stable API surface without forcing full Git recovery tests too early.

---

## the agent's Discretion

- Internal file/module naming
- Rich presenter organization
- Exact model class names

## Deferred Ideas

- Query and undo commands
- MCP integration
- Editor plugins
- Release automation and PyPI publishing
