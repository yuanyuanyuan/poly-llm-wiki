---
phase: 01-foundation-rule-system
plan: 01
subsystem: cli-foundation
tags: [python, typer, packaging, pytest]
requires: []
provides:
  - Python package skeleton with Typer CLI root
  - `polywiki init` command stub
  - CLI smoke tests
affects: [phase-1, cli, init]
tech-stack:
  added: [typer, pydantic, PyYAML, rich, pytest]
  patterns: [src-layout, typer-root-app, subprocess-cli-smoke-tests]
key-files:
  created: [pyproject.toml, src/polywiki/__init__.py, src/polywiki/__main__.py, src/polywiki/cli.py, src/polywiki/commands/__init__.py, src/polywiki/commands/init.py, tests/test_cli_smoke.py]
  modified: []
key-decisions:
  - "Use setuptools-backed `pyproject.toml` metadata with a `polywiki = polywiki.cli:app` console script."
  - "Keep `init` as a command stub until scaffold services land in Plan 01-02."
patterns-established:
  - "CLI commands live under `src/polywiki/commands/` and register through `src/polywiki/cli.py`."
  - "Smoke tests run the CLI through `python -m polywiki` with `PYTHONPATH=src` for source-tree validation."
requirements-completed: [INIT-01]
duration: 14 min
completed: 2026-04-15T11:03:07Z
---

# Phase 1 Plan 01: CLI Skeleton Summary

**Python `src/` package with Typer root app, `polywiki init` stub, and smoke-tested command discovery**

## Performance

- **Duration:** 14 min
- **Started:** 2026-04-15T10:49:00Z
- **Completed:** 2026-04-15T11:03:07Z
- **Tasks:** 3
- **Files modified:** 7

## Accomplishments

- Added `pyproject.toml` project metadata, dependency declarations, and console script entrypoint.
- Created the `src/polywiki/` package with `__main__.py`, root Typer app, and `init` command stub.
- Added smoke tests that verify root help and `init` command discovery.

## Task Commits

Each task was committed atomically:

1. **Task 1: Add package metadata and entrypoints** - `eca75ee` (chore)
2. **Task 2: Assemble the Typer root application** - `b7d35b3` (feat)
3. **Task 3: Add CLI smoke tests** - `5ff9734` (test)

## Files Created/Modified

- `pyproject.toml` - Python package metadata, runtime dependencies, dev extra, and console entrypoint.
- `src/polywiki/__init__.py` - Package version metadata.
- `src/polywiki/__main__.py` - `python -m polywiki` entrypoint.
- `src/polywiki/cli.py` - Root Typer app and `init` command registration.
- `src/polywiki/commands/__init__.py` - Command package marker.
- `src/polywiki/commands/init.py` - Placeholder `init` command with `--json` support.
- `tests/test_cli_smoke.py` - CLI help and command-discovery smoke tests.

## Decisions Made

- Used a Typer callback to force command-group behavior so `init` remains visible as a subcommand even while it is the only command.
- Used `PYTHONPATH=src` inside source-tree smoke tests to preserve the `src` layout before editable installation is configured.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] Added Typer callback to prevent single-command flattening**
- **Found during:** Task 3 (CLI smoke test)
- **Issue:** Typer flattened the single `init` command into the root command, so root help did not show `PolyWiki` command-group help or an `init` subcommand.
- **Fix:** Added an `@app.callback()` function in `src/polywiki/cli.py` to keep the root app as a command group.
- **Files modified:** `src/polywiki/cli.py`
- **Verification:** `python3 -m pytest tests/test_cli_smoke.py -q` passed and root help shows the `init` command.
- **Committed in:** `b7d35b3`

---

**Total deviations:** 1 auto-fixed (Rule 3 - Blocking)
**Impact on plan:** No scope change; the fix was necessary for the planned command-discovery behavior.

## Issues Encountered

- Local Python environment initially lacked `typer`, `rich`, and `pytest`. Installed missing user-level dependencies for validation.
- Editable install was not supported by the local pip/build backend combination, so tests use `PYTHONPATH=src` source-tree execution for now.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

Plan 01-02 can now wire real scaffold and config services into the existing `init` command.

## Self-Check: PASSED

- `python3 -m pytest tests/test_cli_smoke.py -q` passed.
- `PYTHONPATH=src python3 -m polywiki --help` shows PolyWiki root help and `init`.

---
*Phase: 01-foundation-rule-system*
*Completed: 2026-04-15*
