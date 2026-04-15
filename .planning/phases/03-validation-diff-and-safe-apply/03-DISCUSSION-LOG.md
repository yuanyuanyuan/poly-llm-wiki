# Phase 3: Validation, Diff, and Safe Apply - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-04-15
**Phase:** 3-Validation, Diff, and Safe Apply
**Areas discussed:** Manifest validation source, Warning vs error policy, Diff baseline, Confirm safety, Index strategy, Abort recovery

---

## Manifest Validation Source

| Option | Description | Selected |
|--------|-------------|----------|
| Draft-first with manifest fallback (Recommended) | `polywiki manifest` prefers `draft_manifest.json`, falls back to the batch `manifest.json`, and re-syncs content from preview files when available | ✓ |
| Draft-only strict mode | Refuse to run unless `draft_manifest.json` exists | |
| Preview-tree-only mode | Ignore manifest metadata and infer everything from files | |

**User's choice:** `[auto]` Selected draft-first with manifest fallback.
**Notes:** Preserves the frozen design while remaining compatible with Phase 2 batches that already ship a `manifest.json`.

---

## Warning vs Error Policy

| Option | Description | Selected |
|--------|-------------|----------|
| Strict schema, soft content warnings (Recommended) | Missing/invalid fields, duplicate paths, invalid targets, and impossible deletes fail; missing sections and banned terms warn | ✓ |
| Warn on almost everything | Keep the pipeline permissive and push fixes to later commands | |
| Fail on every mismatch | Treat warnings and recoverable mismatches as hard errors | |

**User's choice:** `[auto]` Selected strict schema with soft content warnings.
**Notes:** Matches the design doc and keeps operators moving without hiding broken contracts.

---

## Diff Baseline

| Option | Description | Selected |
|--------|-------------|----------|
| Validated batch vs current wiki (Recommended) | Use the normalized manifest actions plus current preview content to diff against `wiki/` | ✓ |
| Preview tree only | Ignore manifest actions and compare files strictly by directory contents | |
| Manifest JSON only | Diff stored `changes[].content` without checking the preview tree | |

**User's choice:** `[auto]` Selected validated batch vs current wiki.
**Notes:** This preserves delete semantics while still reflecting manual preview edits.

---

## Confirm Safety

| Option | Description | Selected |
|--------|-------------|----------|
| Hard dirty-worktree gate plus auto-rollback (Recommended) | Block when `wiki/` is dirty, then restore `wiki/` automatically if commit fails after copy | ✓ |
| Best-effort commit | Try to apply even when `wiki/` is dirty | |
| Manual rollback only | Return an error after commit failure and make the user clean up | |

**User's choice:** `[auto]` Selected the hard gate plus automatic rollback.
**Notes:** Safety is part of the product promise, not an optional convenience.

---

## Index Strategy

| Option | Description | Selected |
|--------|-------------|----------|
| Hybrid merge/regenerate rules from design (Recommended) | Auto-generate `index.md` when missing, merge AI-provided updates when present, and warn on missing/dead links | ✓ |
| Always regenerate | Overwrite `index.md` every time regardless of user input | |
| Leave index untouched | Skip `index.md` handling until a later release | |

**User's choice:** `[auto]` Selected the hybrid index strategy.
**Notes:** Keeps the canonical entry page fresh without throwing away intentional structure.

---

## Abort Recovery

| Option | Description | Selected |
|--------|-------------|----------|
| Delete preview and restore `wiki/` to HEAD (Recommended) | `abort` removes the batch and resets tracked/untracked `wiki/` changes back to Git HEAD | ✓ |
| Delete preview only | Assume the user will clean up `wiki/` manually | |
| Restore preview too | Try to preserve preview edits during abort | |

**User's choice:** `[auto]` Selected delete-plus-restore abort recovery.
**Notes:** Matches the design doc and keeps abort a reliable cleanup mechanism.

---

## the agent's Discretion

- Exact internal package split between manifest validation and apply helpers
- Diff text formatting details beyond the design doc's unified-diff requirement
- Commit body wording as long as `[polywiki]` safety notes remain visible

## Deferred Ideas

- Cross-batch collision detection
- Richer diff modes beyond preview-vs-wiki
- Cleanup of old preview batches
