# Phase 3: Validation, Diff, and Safe Apply - Research

**Researched:** 2026-04-15
**Domain:** Manifest normalization, preview-vs-wiki diffing, Git-safe confirm/abort flows
**Confidence:** HIGH

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
- `polywiki manifest <batch-id>` must validate a batch manifest, infer missing fields, normalize `create`/`update`, and emit warnings versus errors using stable codes.
- Validation should consume `draft_manifest.json` when present but remain compatible with Phase 2 batches that currently only have `manifest.json`.
- `polywiki diff <batch-id>` must compare the current preview workspace against the current canonical `wiki/` tree.
- `polywiki confirm <batch-id>` must hard-block on dirty `wiki/`, regenerate or merge `index.md`, stage `wiki/`, and restore safety if commit fails.
- `polywiki abort <batch-id>` must delete the batch and restore `wiki/` to HEAD when cleanup is needed.
- Phase 3 quality requires temp-repo Git integration tests, not just unit tests.

### the agent's Discretion
- Internal package boundaries for validation/apply helpers
- Exact diff JSON structure and human diff presentation
- Commit body formatting beyond required `[polywiki]` notes

### Deferred Ideas (OUT OF SCOPE)
- Orphan preview cleanup, cross-batch collision warnings, and global JSON envelope standardization
- Editor integrations, provider logic, and non-Git fallbacks

</user_constraints>

<research_summary>
## Summary

Phase 3 should build on Phase 2's immutable preview batches by making the manifest and preview tree converge before any review/apply behavior happens. The safest implementation is a two-engine split: a manifest pipeline that validates and normalizes one batch into a stable internal contract, plus an apply engine that uses that normalized contract for diff, confirm, index regeneration, rollback, and abort.

The key integration risk is drift between metadata and editable preview files. Because humans and AI CLIs edit preview markdown directly, the validation step should refresh manifest content from the current preview files when possible. That keeps `manifest`, `diff`, and `confirm` aligned to the workspace the user actually reviewed.

**Primary recommendation:** Implement Phase 3 as `validate_batch_manifest()` → `build_diff_report()` / `confirm_batch()` / `abort_batch()`, with a thin Git adapter and deterministic index helper shared by confirm and abort paths.
</research_summary>

<standard_stack>
## Standard Stack

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| Python stdlib `json` | Python 3.12+ target | Manifest parsing, writing, and error details | Matches the frozen contract without extra dependencies |
| Python stdlib `difflib` | Python 3.12+ target | Unified diff generation | Exactly matches the CLI-style diff requirement |
| Python stdlib `subprocess` | Python 3.12+ target | Git safety commands | Enough for status/add/commit/reset/checkout/clean |
| Python stdlib `shutil` + `pathlib` | Python 3.12+ target | File copy, delete, and path normalization | Fits the repo's existing filesystem-first architecture |
| Pydantic | existing dependency | Validated manifests and command response models | Keeps contracts explicit and testable |

### Supporting
| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| Typer | existing dependency | `manifest`, `diff`, `confirm`, `abort` command entrypoints | Keep command handlers thin |
| pytest | existing dependency | Unit + temp-repo integration tests | Required for safety behavior |
| PyYAML | existing dependency | Existing `AGENTS.md` loading path | Reuse, do not re-parse rules manually |

### Alternatives Considered
| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| `subprocess` Git wrapper | GitPython | Higher dependency surface for a small command set |
| Hand-built diff strings | External diff libraries | Unnecessary for unified diff MVP behavior |
| Manifest-only source of truth | Preview tree + manifest reconciliation | Manifest-only is simpler, but can drift from edited preview content |

</standard_stack>

<architecture_patterns>
## Architecture Patterns

### Pattern 1: Validated batch contract first
**What:** Normalize one batch into a validated manifest object before diff or confirm logic runs.
**When to use:** Every `manifest`, `diff`, and `confirm` invocation.

### Pattern 2: Preview content refresh
**What:** Replace manifest `content` with the current preview file contents when a preview file exists for the change.
**When to use:** Validation for create/update changes so manual preview edits become authoritative.

### Pattern 3: Thin Git adapter
**What:** Keep Git commands in one helper module with explicit methods for dirty checks, staging, commit, and restore.
**When to use:** Confirm and abort safety paths.

### Pattern 4: Deterministic index helper
**What:** Generate link coverage and dead-link warnings from one shared `index.md` helper rather than inlining logic into confirm.
**When to use:** Confirm and later cleanup/validation phases.

### Anti-Patterns to Avoid
- **Applying preview files before manifest validation finishes:** This would mix invalid data with canonical state.
- **Diffing directories without manifest context:** Deletes and normalized action changes would be lost.
- **Restoring `wiki/` with partial Git commands only:** New untracked files can survive unless cleanup is explicit.

</architecture_patterns>

<dont_hand_roll>
## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Line diffing | Custom delta format | `difflib.unified_diff` | Stable, readable, already in stdlib |
| Git state detection | Parsing `.git` internals | `git status --porcelain -- wiki` | Explicit and testable |
| Path validation | Loose string checks scattered around | Central helpers + `Path` roots | Prevents invalid targets and traversal drift |
| Warning payloads | Ad hoc dict shapes | Pydantic warning/result models | Keeps command outputs stable |

**Key insight:** Spend complexity budget on contract normalization and safety guarantees, not custom Git or diff infrastructure.
</dont_hand_roll>

<common_pitfalls>
## Common Pitfalls

### Pitfall 1: Metadata drift from preview files
**What goes wrong:** `manifest.json` says one thing while humans edited preview markdown to another state.
**How to avoid:** Refresh validated content from preview files before diff/confirm.

### Pitfall 2: Dirty-worktree false negatives
**What goes wrong:** Confirm misses staged or unstaged `wiki/` changes and overwrites user work.
**How to avoid:** Treat any porcelain output under `wiki/` as a hard block.

### Pitfall 3: Rollback leaving untracked files behind
**What goes wrong:** Commit failure restores tracked files but leaves new wiki files on disk.
**How to avoid:** Reset, checkout, and clean `wiki/` during rollback/abort helpers.

### Pitfall 4: Index regeneration losing intentional updates
**What goes wrong:** Confirm overwrites `index.md` even when AI CLI provided a curated update.
**How to avoid:** Use the hybrid merge path and append missing links rather than always regenerating.

</common_pitfalls>

<sources>
## Sources

### Primary (HIGH confidence)
- `.planning/PROJECT.md` — product promise and safety constraints
- `.planning/REQUIREMENTS.md` — Phase 3 requirement IDs and command boundaries
- `.planning/ROADMAP.md` — Phase 3 goal and success criteria
- `.planning/phases/02-ingest-preview-compilation/02-CONTEXT.md` — existing preview batch contract
- `.planning/research/ARCHITECTURE.md` — package boundaries and Git adapter direction
- `.planning/research/PITFALLS.md` — Phase 3-specific safety risks
- `/home/stark/.gstack/projects/projects/root-auto-optimize-20260414-1040-design-20260415-123234.zh.md` — frozen manifest/diff/confirm/abort behavior

### Secondary (MEDIUM confidence)
- Current codebase under `src/polywiki/` and `tests/` as of 2026-04-15 — confirms existing ingest batch outputs and CLI patterns available for reuse

</sources>

<metadata>
## Metadata

- Research mode: retrieval-led from local project/design artifacts
- Planning target: Phase 3 execution plans
- No external web research required because the authoritative product contract is already frozen locally

</metadata>
