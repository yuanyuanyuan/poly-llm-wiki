# Phase 4: Hardening, JSON Contracts, and Demo - Research

**Researched:** 2026-04-15
**Domain:** Shared CLI JSON contracts, regression coverage, orphan preview cleanup, source-install onboarding
**Confidence:** HIGH

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
- All primary commands must emit stable `--json` success/error envelopes suitable for automation.
- Reliability work must cover manifest validation, confirm/abort recovery, and concurrent preview behavior, not just unit-level helpers.
- Preview batches may coexist; operators need a documented cleanup path for old orphan previews.
- v1.0 distribution remains source-based, so the repo needs install/demo artifacts instead of PyPI automation.

### the agent's Discretion
- Shared helper names and exact JSON serialization helpers
- Cleanup command flag names and response model shape
- README/demo layout and wording

### Deferred Ideas (OUT OF SCOPE)
- PyPI publishing, release pipelines, or package metadata beyond source install
- Cross-batch overwrite detection and richer preview retention policies
- New editor plugins or non-Git support

</user_constraints>

<research_summary>
## Summary

Phase 4 should harden the CLI without changing the product contract already proven in Phases 1–3. The safest approach is to centralize JSON emission and error serialization in one helper layer, then broaden tests around the real temp-repo flows that already exist. For orphan preview cleanup, the design doc only requires a documented retention threshold and first-class tooling, so a simple age-based `cleanup` command is enough for v1.0.

**Primary recommendation:** Implement Phase 4 as three slices: shared JSON/error helpers for primary commands, broader regression/integration coverage for multi-batch and recovery paths, and a final cleanup/docs/demo slice that adds `polywiki cleanup`, README source-install guidance, and a runnable demo script.
</research_summary>

<standard_stack>
## Standard Stack

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| Python stdlib `json` | Python 3.12+ target | Serialize stable envelopes and manifest errors | Already used across the CLI |
| Pydantic | existing dependency | Shared response models with optional `details` fields | Keeps contracts explicit and testable |
| Typer | existing dependency | CLI command wiring and `--json` option handling | Already anchors the CLI layer |
| pytest | existing dependency | Focused regression and temp-repo integration coverage | Matches the current test harness |
| Python stdlib `datetime` / `os.utime` | Python 3.12+ target | Age-based preview cleanup and test setup | Enough for the 30-day retention rule |

### Alternatives Considered
| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Shared helper layer | Duplicate per-command emitters | Keeps drift and traceback gaps in place |
| Age-based cleanup | Git-history-aware orphan detection | Too complex for v1.0 and not required by the design doc |
| Split tests | One giant CLI E2E file | Harder to maintain and less local to the owning behavior |

</standard_stack>

<architecture_patterns>
## Architecture Patterns

### Pattern 1: Shared JSON emission
**What:** Use one helper to serialize Pydantic responses with optional fields omitted consistently.
**When to use:** Every command that supports `--json`.

### Pattern 2: Exception-to-envelope mapping
**What:** Normalize known domain exceptions into a shared error envelope instead of hand-coding per-command branches.
**When to use:** Command boundaries where config, manifest, or apply services can fail.

### Pattern 3: Conservative cleanup
**What:** Delete only preview batches older than the retention threshold and report retained/deleted IDs explicitly.
**When to use:** `polywiki cleanup` and its tests/docs.

### Pattern 4: Temp-repo verification
**What:** Use full temporary Git repos for safety-critical behaviors, including multiple preview batches and cleanup.
**When to use:** Confirm/abort/cleanup coverage where filesystem and Git state matter.

### Anti-Patterns to Avoid
- **Changing success payloads just to make them uniform:** the design doc already freezes command-specific statuses.
- **Hiding rich error details from manifest validation:** `details` are useful for automation and should remain available when present.
- **Deleting previews opportunistically during unrelated commands:** cleanup should stay explicit in v1.0.

</architecture_patterns>

<dont_hand_roll>
## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| JSON output branching | Ad hoc `if json_mode` logic in every command | Shared emit/error helpers | Reduces drift and missed exception paths |
| Preview retention metadata | New state database | Filesystem mtimes on preview dirs | Sufficient for documented age-based cleanup |
| Demo automation | Giant Python harness | Simple shell demo script | Matches terminal-first onboarding |

**Key insight:** Phase 4 should simplify and stabilize the edges of the CLI, not add a new subsystem.
</dont_hand_roll>

<common_pitfalls>
## Common Pitfalls

### Pitfall 1: Partial JSON standardization
**What goes wrong:** One or two commands still leak raw exceptions or omit stable fields in headless mode.
**How to avoid:** Route every primary command through the same emit/mapping helper.

### Pitfall 2: Cleanup deleting active previews
**What goes wrong:** A cleanup pass removes fresh preview batches that the operator still intends to review.
**How to avoid:** Default to the documented 30-day threshold and never delete newer batches.

### Pitfall 3: Tests only cover unit helpers
**What goes wrong:** Git/reset/recovery behavior regresses even though helper functions still pass unit tests.
**How to avoid:** Keep temp-repo integration tests for confirm/abort/concurrent-batch flows.

### Pitfall 4: Docs drift from shipped commands
**What goes wrong:** README and demo instructions mention flows or install methods that the repo does not actually support.
**How to avoid:** Base docs on the current CLI and validate the demo script in the repo.

</common_pitfalls>

<sources>
## Sources

### Primary (HIGH confidence)
- `.planning/PROJECT.md` — product promise and headless/local-first constraints
- `.planning/REQUIREMENTS.md` — pending Phase 4 requirement IDs
- `.planning/ROADMAP.md` — Phase 4 success criteria and planned slices
- `.planning/STATE.md` — confirms Phase 4 is next and not yet started
- `.planning/phases/03-validation-diff-and-safe-apply/03-CONTEXT.md` — deferred JSON/cleanup scope from Phase 3
- `/home/stark/.gstack/projects/projects/root-auto-optimize-20260414-1040-design-20260415-123234.zh.md` — frozen JSON, cleanup, testing, and install/doc guidance

### Secondary (MEDIUM confidence)
- Current implementation under `src/polywiki/` and `tests/` as of 2026-04-15 — shows where JSON drift and missing cleanup tooling currently live

</sources>

<metadata>
## Metadata

- Research mode: retrieval-led from local planning artifacts and the frozen design doc
- Planning target: Phase 4 execution plans
- No external web research required because the authoritative product/design contract is already local

</metadata>
