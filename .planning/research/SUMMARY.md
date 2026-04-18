# Research Summary: PolyWiki

## Stack

Use a Python CLI core built around `typer`, `pydantic`, `PyYAML`, `rich`, and Python stdlib filesystem/Git orchestration. This keeps the runtime simple while matching the product’s strong schema, JSON, and terminal UX requirements.

## Table Stakes

PolyWiki must nail project bootstrap, ingest of supported text inputs, batch-scoped preview generation, structured manifests, diff/confirm/abort workflows, and stable `--json` contracts.

## Differentiators

The moat is workflow design, not exotic infrastructure: editor-agnostic markdown previews, AI-CLI-writable review loops, and Git-backed explicit confirmation.

## Watch Out For

- Do not re-couple the product to a single editor or plugin.
- Treat dirty-worktree checks and rollback as core product behavior.
- Keep schemas strict and test integration flows against real temporary Git repos.

## Build Order

1. Config/rule loader and shared models
2. CLI skeleton and `init`
3. Ingest preview pipeline
4. Manifest validation
5. Diff / confirm / abort
6. Tests, cleanup, install docs, and demo
