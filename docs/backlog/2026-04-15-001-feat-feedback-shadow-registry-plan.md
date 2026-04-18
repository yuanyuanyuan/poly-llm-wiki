---
title: Feedback Shadow Registry
type: feat
status: active
date: 2026-04-15
origin: docs/brainstorms/2026-04-15-feedback-shadow-registry-requirements.md
---

# Feedback Shadow Registry

## Overview

Add a silent feedback loop to PolyWiki that captures the delta between AI-generated previews and the human-finalized wiki content at `confirm` time. Extract reusable patterns from these diffs and inject them as soft hints into future `ingest` prompts, making the system learn from human corrections without modifying rule files.

## Problem Frame

PolyWiki’s `ingest → preview → confirm` pipeline is stateless. Every `ingest` starts from scratch, so recurring format preferences, terminology choices, or structural corrections made by humans in the preview stage are forgotten. This wastes human confirmation time and prevents the system from compounding value as it is used.

## Requirements Trace

- R1. Capture file-level diffs automatically during `polywiki confirm`
- R2. Persist diff data locally without entering the wiki git history
- R3. Support a global + project pattern inheritance model
- R4. Run a lightweight heuristic extractor (no extra LLM calls) to identify simple patterns from diffs
- R5. Store patterns with metadata: first seen, last seen, frequency, source, confidence, rejection state
- R6. Automatically inject top active patterns as soft hints into the next `ingest` prompt
- R7. Present hints conservatively so they never override explicit `AGENTS.md` rules
- R8. Rejected patterns must never be injected again
- R9. Provide `polywiki feedback report` for human-readable supervision
- R10. Provide `polywiki feedback reject <id>` and `polywiki feedback clear` for human control
- R11. Support `--json` output on all feedback commands

## Scope Boundaries

- Assumes the PolyWiki core CLI skeleton (`ingest`, `confirm`, preview/wiki directory model) already exists.
- Does not implement the v1.1 LLM-powered periodic pattern summarizer.
- Does not auto-write to `AGENTS.md` or any project rule file.
- Does not perform paragraph/sentence-level fine diffs (file-level only).

## Context & Research

### Relevant Code and Patterns

- PolyWiki is currently in design-only phase; no source implementation exists yet. This plan assumes a conventional Python CLI layout under `polywiki/` with `commands/` for Typer subcommands and `core/` for shared utilities.
- The existing `autoresearch/` CLI in the repo demonstrates agent-native CLI patterns and `--json` output conventions that PolyWiki should follow.
- The design documents in `docs/design/archive/` define the preview directory model (`~/.polywiki/preview/<batch-id>/`) and the confirm workflow.

### Institutional Learnings

- The `autoresearch/` project uses a modify → verify → keep/discard loop. Feedback Shadow Registry applies the same philosophy to human corrections: record, learn, and selectively reuse.

## Key Technical Decisions

- **File-level diff + heuristic extraction**: Keeps the MVP free of additional LLM costs while still delivering a compounding benefit. The heuristic engine will be rule-based and extensible.
- **JSON file store for patterns**: Aligns with PolyWiki’s file-system-first storage model. Patterns live in `~/.polywiki/feedback/` alongside previews.
- **Soft-hint injection via prompt appendix**: Patterns are appended to the ingest prompt as natural-language observations rather than system-level directives. This preserves human editorial supremacy and avoids rule conflicts.

## Open Questions

### Resolved During Planning

- **Where should feedback data live?** In `~/.polywiki/feedback/` to stay consistent with the existing PolyWiki storage model.
- **How aggressively should patterns influence ingest?** Conservative: top-N soft hints only, never hard rules.

### Deferred to Implementation

- [Technical] Exact heuristic ruleset for the MVP extractor (title prefix, section rename, list format, keyword swap).
- [Technical] Optimal placement of hints in the LLM prompt (system vs user message) for reliable attention.
- [Technical] Choice of JSON vs JSONL for raw diff logs and pattern stores.

## Implementation Units

- [ ] **Unit 1: Diff Capture Engine**

**Goal:** Automatically record file-level diffs between a batch preview and the confirmed wiki state.

**Requirements:** R1, R2

**Dependencies:** PolyWiki `confirm` command skeleton exists.

**Files:**
- Create: `polywiki/feedback/capture.py`
- Modify: `polywiki/commands/confirm.py`
- Test: `tests/feedback/test_capture.py`

**Approach:**
- Hook into the confirm flow after the preview is copied to `wiki/`.
- Walk both directories and compute a content diff for every file.
- Serialize the result as `{path, action, preview_content, wiki_content}`.
- Write the raw diff log to `~/.polywiki/feedback/raw/<project>/<batch-id>.json`.

**Test scenarios:**
- Happy path: confirm a batch where a title was edited; diff captures the title change.
- Edge case: confirm a batch with no human edits; diff is empty and no noise is recorded.
- Edge case: confirm a batch that adds a brand-new file; diff shows `action: create`.
- Error path: invalid or missing batch-id; command fails gracefully with a clear message.

**Verification:**
- Running confirm on a modified preview produces a non-empty raw diff file at the expected path.

---

- [ ] **Unit 2: Pattern Store & Inheritance**

**Goal:** Provide a durable, two-tier store for feedback patterns.

**Requirements:** R3, R5

**Dependencies:** Unit 1 (raw diffs exist to seed the store).

**Files:**
- Create: `polywiki/feedback/store.py`
- Test: `tests/feedback/test_store.py`

**Approach:**
- Define a `Pattern` dataclass with `id`, `type`, `description`, `first_seen`, `last_seen`, `frequency`, `source_project`, `confidence`, `rejected`.
- Persist global patterns to `~/.polywiki/feedback/patterns/global.json` and project patterns to `~/.polywiki/feedback/patterns/<project>.json`.
- Provide `load_active(project)` that merges global and project patterns, filtering out rejected entries, with project entries taking precedence on id/type match.

**Test scenarios:**
- Happy path: write a project pattern and read it back merged with global patterns.
- Edge case: global and project define the same pattern type; project version wins.
- Edge case: a pattern is marked rejected; it is excluded from active results.
- Integration: concurrent writes from rapid confirms do not corrupt the JSON store.

**Verification:**
- Store round-trips patterns correctly and the merged active set respects precedence and rejection state.

---

- [ ] **Unit 3: Heuristic Pattern Extractor**

**Goal:** Extract simple, reusable patterns from a single batch diff without calling an LLM.

**Requirements:** R4, R5

**Dependencies:** Unit 2 (pattern store exists).

**Files:**
- Create: `polywiki/feedback/extractor.py`
- Test: `tests/feedback/test_extractor.py`

**Approach:**
- Implement a small rules engine that scans file-level diffs for known pattern shapes:
  1. **Title prefix change** — detect when `# <old>` becomes `# <new>` with added/removed prefix text.
  2. **Section rename** — detect `## <old>` → `## <new>`.
  3. **List format** — detect bullet symbol switches (`-` ↔ `*`).
  4. **Keyword swap** — detect recurring word replacements in body text.
- For each match, upsert a pattern into the store, incrementing frequency and updating timestamps.
- Confidence is a function of frequency (e.g., 2+ occurrences → medium, 5+ → high).

**Test scenarios:**
- Happy path: a diff changes a heading from `## Decision` to `## Conclusion`; extractor emits a section-rename pattern.
- Edge case: a diff contains a complex rewrite that matches no heuristic; extractor returns empty and the store is unchanged.
- Integration: extractor updates an existing pattern’s frequency and `last_seen` when the same correction appears again.

**Verification:**
- After running the extractor on a batch with a title change, the store contains a new or updated pattern of type `title-prefix`.

---

- [ ] **Unit 4: Hint Injection for Ingest**

**Goal:** Automatically surface active patterns as soft hints during `polywiki ingest`.

**Requirements:** R6, R7, R8

**Dependencies:** Unit 3 (patterns exist in the store).

**Files:**
- Create: `polywiki/feedback/hints.py`
- Modify: `polywiki/commands/ingest.py`
- Test: `tests/feedback/test_hints.py`

**Approach:**
- Before calling the LLM, load active patterns for the current project via the store.
- Sort by confidence and recency, then take the top N (suggest N=5 for MVP).
- Render a short natural-language hint block, e.g.:
  > "Recent review trends: the user tends to add quarter prefixes to titles and prefers 'Conclusion' over 'Decision' for section headings."
- Append the hint block to the prompt (as a soft system/user appendix). Do not embed it as a hard rule.

**Test scenarios:**
- Happy path: active patterns exist; the rendered prompt includes the soft-hint block.
- Edge case: no active patterns exist; the prompt remains unchanged.
- Edge case: all patterns are rejected; the prompt remains unchanged.
- Integration: after a pattern is rejected, the next ingest prompt no longer includes it.

**Verification:**
- A test diff→extract→ingest sequence demonstrates that a repeated correction causes the next prompt to include the corresponding hint.

---

- [ ] **Unit 5: CLI Feedback Commands**

**Goal:** Give humans visibility and control over the feedback registry.

**Requirements:** R9, R10, R11

**Dependencies:** Unit 2 (store interface exists).

**Files:**
- Create: `polywiki/commands/feedback.py`
- Test: `tests/commands/test_feedback.py`

**Approach:**
- `polywiki feedback` — list active patterns in a compact terminal table; support `--json`.
- `polywiki feedback report` — emit a human-readable summary with stats (total patterns, top types, source distribution, most recent corrections).
- `polywiki feedback reject <pattern-id>` — mark a pattern as rejected in the store.
- `polywiki feedback clear --project <name>` — delete all patterns for the specified project. Global clear is opt-in with an explicit `--global` flag to prevent accidents.

**Test scenarios:**
- Happy path: `feedback` displays active patterns after a confirmed batch.
- Happy path: `feedback reject <id>` succeeds and the pattern disappears from subsequent `feedback` output.
- Error path: `feedback reject` with a non-existent id returns a clear error.
- Edge case: `feedback clear` without `--global` only clears the current project.

**Verification:**
- Each command has corresponding tests and supports `--json` with valid output.

## System-Wide Impact

- **Interaction graph:** `confirm` now triggers a side effect in `~/.polywiki/feedback/`. `ingest` now reads from that same directory before calling the LLM.
- **Error propagation:** If feedback capture or extraction fails, it must not block confirm. Errors should be logged/warned but the confirm should succeed.
- **State lifecycle risks:** Orphaned raw diff files may accumulate. A lightweight cleanup strategy (e.g., delete raw diffs older than 30 days when a new batch is confirmed) can be added later.
- **API surface parity:** All new CLI commands follow the existing `--json` contract.
- **Unchanged invariants:** The contents of `wiki/` and `raw/` are never modified by the feedback system.

## Risks & Dependencies

| Risk | Mitigation |
|------|------------|
| PolyWiki core CLI not yet implemented | This plan assumes `ingest` and `confirm` skeletons exist; if not, they must be built first or this work must be sequenced after them. |
| Heuristic extractor misses complex patterns | Accepted for MVP. The rule engine is designed to be extensible, and v1.1 will add LLM summarization for deeper patterns. |
| Hints cause LLM overfitting or confusion | Keep hints as observations, not rules. Limit to top 5 patterns and use neutral phrasing. |
| Feedback store corruption from rapid confirms | Use atomic write-temp-then-rename for JSON store updates. |

## Documentation / Operational Notes

- Update the PolyWiki CLI help text to document the new `feedback` subcommand group.
- Consider adding a short section to the project README explaining how the feedback loop works and how to clear patterns if the user wants to start fresh.

## Sources & References

- **Origin document:** [docs/brainstorms/2026-04-15-feedback-shadow-registry-requirements.md](../brainstorms/2026-04-15-feedback-shadow-registry-requirements.md)
- Related design: `docs/design/archive/DESIGN-agent-native-20260415.zh.md`
