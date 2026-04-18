# Architecture Research: PolyWiki

## Proposed system shape

PolyWiki should stay as a single-process CLI application with clear module boundaries around config, ingest, manifest validation, and safe apply.

## Major components

### 1. CLI Surface
- Commands: `init`, `ingest`, `manifest`, `diff`, `confirm`, `abort`, `cleanup`
- Responsibility: argument parsing, human output, `--json` responses, exit codes
- Depends on: every downstream service module

### 2. Config and Rule Loader
- Reads `~/.polywiki/global/` plus project-level `AGENTS.md`
- Validates frozen YAML schema
- Produces merged runtime settings with shallow overrides
- Depends on: YAML parser + schema models

### 3. Ingest Engine
- Discovers supported inputs in `raw/` or user-provided paths
- Computes template suggestions from filename and content heuristics
- Builds preview batches under `.polywiki/preview/<batch-id>/`
- Depends on: config/rules + manifest writer

### 4. Manifest Pipeline
- Validates `draft_manifest.json`
- Fills inferred fields (`title`, `is_new`, normalized `action`)
- Emits warnings and errors using stable codes
- Depends on: Pydantic models + config/rules

### 5. Diff / Apply Engine
- Computes preview-vs-wiki diff
- Confirms only when `wiki/` is Git-clean
- Copies preview into `wiki/`, refreshes `index.md`, stages and commits
- Auto-rolls back or aborts when failures occur
- Depends on: manifest pipeline + Git adapter + filesystem utilities

### 6. Git Adapter
- Thin wrapper around `git status`, `git add`, `git commit`, `git reset`, `git checkout`
- Keeps command invocation isolated and testable
- Depends on: `subprocess`

## Data flow

1. `init` creates the project scaffold and `AGENTS.md` rules.
2. `ingest` scans inputs and creates a new immutable preview batch.
3. Humans or AI CLIs edit preview markdown directly.
4. `manifest` validates and normalizes the draft contract.
5. `diff` shows delta from preview to current `wiki/`.
6. `confirm` applies the batch to `wiki/` and commits.
7. `abort` discards a batch and restores safety if needed.

## Suggested build order

1. Config/rule loader and shared models
2. CLI skeleton and project bootstrap
3. Ingest engine and preview writer
4. Manifest validation pipeline
5. Diff / confirm / abort engine
6. Cleanup, tests, and demo flow

## Boundary rules

- Keep preview and `wiki/` as filesystem truth; do not mirror them in a database.
- Keep JSON output generation close to domain models so human and machine outputs stay consistent.
- Keep Git commands in one place so rollback logic is auditable.
