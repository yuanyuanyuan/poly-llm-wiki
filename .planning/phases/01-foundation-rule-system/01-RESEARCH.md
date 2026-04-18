# Phase 1: Foundation & Rule System - Research

**Researched:** 2026-04-15
**Domain:** Python CLI foundation, project scaffolding, YAML rule validation
**Confidence:** HIGH

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
- Build the MVP on Python 3.12+ with a Typer-based multi-command CLI and a `src/polywiki/` package layout.
- Use Pydantic models for schema-boundary validation and keep Rich limited to human-oriented output while `--json` responses bypass presentation layers.
- Treat PolyWiki project `AGENTS.md` as a YAML-first data contract that matches the frozen MVP schema; parse it with strict validation rather than best-effort inference.
- Load defaults from `~/.polywiki/global/` and apply project overrides with shallow replacement only; deep merge is explicitly out of scope for the MVP.
- `polywiki init` should create a minimal but ready-to-use scaffold with `raw/`, `wiki/`, `.polywiki/preview/`, `schema/templates/`, and a root `AGENTS.md`.
- Seed project-local templates during init so users can override them explicitly inside `schema/templates/` instead of depending on hidden global state.
- Lock the success/error JSON envelope conventions for initialization and config-loading commands during Phase 1 instead of retrofitting them later.
- Add Phase 1 unit coverage for schema parsing, config layering, and scaffold generation now; defer broader end-to-end Git recovery tests to the hardening phase.

### the agent's Discretion
- Internal module and file naming beneath `src/polywiki/`
- Whether Rich helpers live in dedicated presentation modules or near command handlers
- Exact class names for config and schema models, as long as external contracts stay stable

### Deferred Ideas (OUT OF SCOPE)
- Ingest heuristics, preview writing, and manifest generation belong to Phase 2.
- Manifest normalization, diff rendering, confirm, and rollback belong to Phase 3.
- Query, undo helpers, MCP integration, editor plugins, and release automation remain future-phase work.

</user_constraints>

<research_summary>
## Summary

Phase 1 should follow standard Python packaging and CLI practices: use a `src/` layout, define the command surface in a single Typer app, keep filesystem orchestration in regular modules backed by `pathlib` / `shutil`, and put all project-rule validation behind Pydantic models fed from YAML. The current ecosystem strongly favors Pydantic v2-style models, Typer’s command groups, and pytest’s `src`-layout testing guidance for new CLIs.

The practical implication is to separate three concerns early: CLI wiring, scaffold writing, and rule/config loading. That avoids later refactors when ingest, manifest, and confirm logic arrive. It also fits the product promise of plain files and predictable JSON envelopes, because the command layer can stay thin while domain code owns validation and file generation.

**Primary recommendation:** Implement Phase 1 as a three-layer Python CLI foundation: Typer entrypoint → init/scaffold services → Pydantic-backed YAML/config loader, with `src` layout and pytest coverage from day one.
</research_summary>

<standard_stack>
## Standard Stack

The established libraries/tools for this domain:

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| Python | 3.12+ target | Runtime baseline | Modern typing, `pathlib` ergonomics, and current packaging expectations |
| Typer | 0.24.1 | CLI app, commands, typed options | Official docs center it on modern typed CLIs with Click under the hood |
| Pydantic | 2.13.0 | Schema validation and structured models | Official docs position models as the core validation boundary |
| PyYAML | 6.0.3 | Parse project `AGENTS.md` YAML | Mature, lightweight YAML parser for the MVP contract |

### Supporting
| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| Rich | 15.0.0 | Human-friendly banners/tables | Use for non-JSON CLI output only |
| pytest | 9.0.3 | Unit and integration tests | Use for scaffold, schema, and config behavior checks |
| Python stdlib (`pathlib`, `shutil`, `subprocess`, `json`) | Python 3.12+ | Filesystem, process, and output primitives | Use for scaffolding and later Git/file orchestration |

### Alternatives Considered
| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Typer | Click directly | More manual typing and command wiring |
| Pydantic | Dataclasses + hand-written validators | Lower dependency count, but much weaker schema/error ergonomics |
| PyYAML | `ruamel.yaml` | Better round-tripping, but unnecessary complexity for parse-first MVP |

**Installation:**
```bash
pip install typer pydantic PyYAML rich pytest
```
</standard_stack>

<architecture_patterns>
## Architecture Patterns

### Recommended Project Structure
```
src/
└── polywiki/
    ├── __init__.py        # package version / public metadata
    ├── __main__.py        # python -m polywiki entrypoint
    ├── cli.py             # Typer app assembly
    ├── commands/
    │   └── init.py        # init command handler
    ├── config/
    │   ├── loader.py      # global/project rule loading
    │   ├── models.py      # shared JSON envelope + runtime models
    │   └── agents_rules.py# AGENTS.md schema
    ├── scaffold.py        # directory/file creation
    └── templates/
        ├── registry.py    # global/project template discovery
        └── defaults/      # packaged default templates
tests/
```

### Pattern 1: Single app assembly
**What:** Build one top-level Typer app and register command modules into it.
**When to use:** Always for the CLI root so later phases can add commands without rewriting entrypoints.
**Example:**
```python
# Source idea: Typer command tutorial
import typer

app = typer.Typer(help="PolyWiki CLI")
```

### Pattern 2: Schema-at-boundary validation
**What:** Parse raw YAML into Pydantic models before business logic touches it.
**When to use:** Any time project rules or JSON command responses cross the CLI/service boundary.
**Example:**
```python
# Source idea: Pydantic models docs
from pydantic import BaseModel

class CommandResult(BaseModel):
    status: str
```

### Pattern 3: `src` layout with pytest import mode
**What:** Keep importable package code under `src/` and tests outside it.
**When to use:** New Python libraries / CLIs to avoid accidental local-import drift.
**Example:**
```toml
[tool.pytest.ini_options]
addopts = ["--import-mode=importlib"]
testpaths = ["tests"]
```

### Anti-Patterns to Avoid
- **Ad hoc YAML parsing:** Loading dicts and branching on keys manually will make the frozen schema brittle and error messages inconsistent.
- **Deep-merging config by default:** The product explicitly promises shallow override semantics; clever recursive merges would violate the design doc.
- **Overwriting the repo’s own `AGENTS.md` during tests:** Scaffold tests must use temp directories so product-generated files never clobber workspace instructions.
</architecture_patterns>

<dont_hand_roll>
## Don't Hand-Roll

Problems that look simple but have existing solutions:

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| CLI parsing | Custom `argparse` tree for every command | Typer | Typed options, help text, and subcommands are already solved |
| Schema validation | Manual dict checks with custom exceptions | Pydantic models | Better validation errors and reusable models |
| Path handling | String concatenation for project scaffolds | `pathlib.Path` | Safer cross-platform path composition |
| Directory copies | Manual recursive copy logic | `shutil.copytree` | Standard-library handling already exists for later preview apply flows |

**Key insight:** Phase 1 should spend complexity budget on product semantics, not re-implementing mature CLI, schema, or filesystem primitives.
</dont_hand_roll>

<common_pitfalls>
## Common Pitfalls

### Pitfall 1: Mixing runtime policy with presentation
**What goes wrong:** Human-readable output logic leaks into JSON-mode code paths.
**Why it happens:** CLI code owns both domain logic and output formatting.
**How to avoid:** Return structured results from services first, then render them for text mode.
**Warning signs:** Conditionals like `if json_mode` scattered across loader/scaffold modules.

### Pitfall 2: Letting local tests depend on the workspace root
**What goes wrong:** Tests accidentally read or overwrite the repository’s real `AGENTS.md` and `.planning/` files.
**Why it happens:** Scaffold code uses `Path.cwd()` implicitly instead of explicit roots.
**How to avoid:** Make every scaffold/config function accept an explicit root path and test with `tmp_path`.
**Warning signs:** Tests pass only when run from repo root.

### Pitfall 3: Hiding template precedence rules
**What goes wrong:** Operators cannot tell whether defaults came from global templates or project overrides.
**Why it happens:** Discovery logic mutates paths implicitly or deep merges file contents.
**How to avoid:** Keep template discovery explicit: packaged defaults → global overrides → project overrides, with shallow replacement only.
**Warning signs:** Support code starts “guessing” missing sections across template sources.
</common_pitfalls>

<code_examples>
## Code Examples

Verified patterns from official sources:

### Typer app entrypoint
```python
# Source: https://typer.tiangolo.com/tutorial/commands/
import typer

app = typer.Typer(no_args_is_help=True)
```

### Pydantic model boundary
```python
# Source: https://docs.pydantic.dev/latest/concepts/models/
from pydantic import BaseModel, Field

class ErrorEnvelope(BaseModel):
    status: str = Field(default="error")
    error_code: str
    message: str
```

### Filesystem-safe scaffold creation
```python
# Source ideas: pathlib + shutil docs
from pathlib import Path

def ensure_directory(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)
```
</code_examples>

<sota_updates>
## State of the Art (2024-2026)

What's changed recently:

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Pydantic v1-style configs everywhere | Pydantic v2 model APIs | 2023+ | New projects should plan against v2 conventions |
| Flat-layout packages by default | `src` layout recommended for many packages | Current PyPA guidance | Reduces accidental import leakage in tests |
| Test setup without explicit import mode | `pytest` good-practice guidance favors clearer import behavior | Ongoing | Helps Phase 1 tests reflect installed-package behavior |

**New tools/patterns to consider:**
- Typed CLI command trees with Typer command groups
- Explicit `pyproject.toml`-first packaging and test configuration

**Deprecated/outdated:**
- Implicit `setup.py`-only packaging as the primary project definition
- Hand-written validation trees in place of reusable schema models
</sota_updates>

<open_questions>
## Open Questions

1. **Which build backend should Phase 1 choose?**
   - What we know: A `pyproject.toml`-first package is the standard path.
   - What's unclear: Whether to use `hatchling`, `setuptools`, or another backend for the first implementation.
   - Recommendation: Choose one lightweight backend in Plan 01 and keep the rest of the layout backend-agnostic.

2. **How aggressively should Phase 1 enforce Python 3.12 locally?**
   - What we know: The product target is Python 3.12+, but the current shell environment is Python 3.10.
   - What's unclear: Whether implementation should pin `requires-python >=3.12` immediately or keep syntax temporarily compatible while bootstrapping.
   - Recommendation: Plan for `>=3.12` in project metadata, but make execution tasks verify local toolchain readiness before implementation proceeds.
</open_questions>

<sources>
## Sources

### Primary (HIGH confidence)
- https://typer.tiangolo.com/tutorial/commands/ — Typer command/app structure
- https://docs.pydantic.dev/latest/concepts/models/ — Pydantic model boundaries and validation role
- https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/ — `src` layout guidance
- https://docs.pytest.org/en/stable/explanation/goodpractices.html — pytest project layout and good practices
- https://docs.python.org/3/library/pathlib.html — path handling primitives
- https://docs.python.org/3/library/shutil.html#shutil.copytree — directory copy behavior for later phases
- https://docs.python.org/3/library/subprocess.html — subprocess orchestration for Git/file commands

### Secondary (MEDIUM confidence)
- PyPI version index checks on 2026-04-15 for `typer`, `pydantic`, `rich`, `PyYAML`, and `pytest`

</sources>

<metadata>
## Metadata

**Research scope:**
- Core technology: Python CLI packaging + YAML/config validation
- Ecosystem: Typer, Pydantic, PyYAML, Rich, pytest
- Patterns: src layout, schema-at-boundary validation, explicit scaffold services
- Pitfalls: config merging, workspace clobbering, mixed JSON/text output

**Confidence breakdown:**
- Standard stack: HIGH — grounded in official docs and current package index
- Architecture: HIGH — aligns with PyPA, Typer, and Pydantic guidance
- Pitfalls: HIGH — directly tied to the product’s constraints and current repo shape
- Code examples: HIGH — based on official documentation patterns

**Research date:** 2026-04-15
**Valid until:** 2026-05-15
</metadata>

---
*Phase: 01-foundation-rule-system*
*Research completed: 2026-04-15*
*Ready for planning: yes*
