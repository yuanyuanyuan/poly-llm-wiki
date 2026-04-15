# PolyWiki

## What This Is

PolyWiki is a local-first, editor-agnostic knowledge compiler for AI-native developers who live in terminal and SSH workflows. It turns curated `raw/` notes into a batch-scoped preview of ordinary markdown files, lets humans or AI CLIs refine that preview, and only writes into the canonical `wiki/` after explicit confirmation and Git-backed safety checks.

## Core Value

An agent can compile notes into a plain-markdown preview that a human can inspect and explicitly approve before anything reaches the canonical wiki.

## Requirements

### Validated

- [x] Operators can initialize projects with global defaults plus per-project overrides. *(validated in Phase 1)*
- [x] Operators can compile supported raw files into immutable preview batches with structured manifests. *(validated in Phase 2)*
- [x] Humans and AI CLIs can inspect, edit, diff, confirm, or abort preview batches safely. *(validated in Phase 3)*
- [x] Every confirmed change remains reversible through Git-backed safety and rollback behavior. *(validated in Phase 3)*
- [x] Operators can rely on stable JSON contracts, cleanup old preview batches, and follow source-install/demo docs. *(validated in Phase 4)*
- [x] Completed phases 1-4 now have formal verification evidence and the milestone audit passes cleanly. *(validated in Phase 5)*

### Active

- None — Phase 5 closed the verification-evidence gap and the milestone is ready for wrap-up.

### Out of Scope

- Direct LLM invocation — PolyWiki stays provider-agnostic and lets external AI CLIs generate content.
- Built-in content fetching — `raw/` is supplied by external tools or manual workflows in v1.0.
- Binary parsing for PDF, image, audio, or video files — only text-like inputs are parsed in v1.0.
- Non-Git repositories — Git is the atomicity and rollback substrate for the MVP.
- Editor-specific plugins — VS Code, Obsidian, and other integrations wait until the CLI loop is proven.

## Context

- The target user is a one-person, AI-native builder juggling product, design, engineering, operations, and learning work.
- Existing wiki-style note tools do not fit well across WSL, Windows, SSH, and AI CLI workflows, so the core product must not depend on any specific editor.
- Preview batches must be ordinary markdown directories so humans, VS Code, Neovim, Obsidian, Claude Code, and Codex can all operate on the same artifact.
- Safety is part of the product promise: blocking confirmation, dirty-worktree checks, rollback, and Git commit history are not optional niceties.
- The design doc already freezes the MVP contract for `AGENTS.md`, `manifest.json`, `polywiki manifest`, `diff`, `confirm`, `abort`, `--json` output expectations, and source-install onboarding.

## Constraints

- **Runtime**: CLI-first on Linux/WSL/SSH — every primary command must work headlessly and support `--json`.
- **Storage**: Local-first filesystem layout — preview and wiki artifacts remain ordinary files and directories.
- **Safety**: Human confirmation is mandatory before writing to `wiki/`.
- **Compatibility**: Project rules live in structured YAML within `AGENTS.md` and must remain forward-compatible with a later DSL.
- **Scope**: v1.0 excludes content fetching, binary parsing, non-Git support, and editor plugins to keep the core loop shippable.

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Use preview directories of standard markdown files | Keeps humans and AI CLIs on the same review artifact without editor lock-in | Phase 2 complete |
| Generate `manifest.json` alongside preview files | Gives agents a structured change contract without inferring directory state | Phase 2 complete |
| Require explicit confirm before writing `wiki/` | Protects canonical knowledge quality for a one-person operator | Phase 3 complete |
| Use Git commits as the rollback boundary | Avoids inventing custom transaction infrastructure in the MVP | Phase 3 complete |
| Use global defaults plus project overrides | Supports multiple projects without duplicating template maintenance | Phase 1 complete |
| Standardize `--json` errors through a shared envelope | Keeps headless automation stable without flattening command-specific success payloads | Phase 4 complete |
| Add explicit orphan preview cleanup as a CLI command | Preserves batch coexistence while giving operators a documented retention workflow | Phase 4 complete |
| Backfill verification inside the original phase directories | Closes the milestone audit gap without inventing fake feature ownership | Phase 5 complete |

## Evolution

This document evolves at phase transitions and milestone boundaries.

**After each phase transition** (via `/gsd-transition`):
1. Requirements invalidated? → Move to Out of Scope with reason
2. Requirements validated? → Move to Validated with phase reference
3. New requirements emerged? → Add to Active
4. Decisions to log? → Add to Key Decisions
5. "What This Is" still accurate? → Update if drifted

**After each milestone** (via `/gsd-complete-milestone`):
1. Full review of all sections
2. Core Value check — still the right priority?
3. Audit Out of Scope — reasons still valid?
4. Update Context with current state

---
*Last updated: 2026-04-15 after Phase 5 verification backfill and audit closure*
