# Phase 4: Hardening, JSON Contracts, and Demo - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-04-15
**Phase:** 4-Hardening, JSON Contracts, and Demo
**Areas discussed:** JSON envelope strategy, Error-code handling, Coverage scope, Orphan preview cleanup, Install/demo onboarding

---

## JSON Envelope Strategy

| Option | Description | Selected |
|--------|-------------|----------|
| Shared error envelope + command-specific success payloads (Recommended) | Keep each command's success `status` domain-specific, but centralize error serialization and optional `details` payloads | ✓ |
| One giant universal envelope | Wrap every command response in the same top-level `data` object | |
| Leave per-command emitters in place | Accept today's ad hoc JSON handling and only patch obvious gaps | |

**User's choice:** `[auto]` Selected shared error envelopes with command-specific success payloads.
**Notes:** This matches the frozen design examples while fixing current command drift and traceback leakage.

---

## Error-Code Handling

| Option | Description | Selected |
|--------|-------------|----------|
| Preserve existing known codes and normalize serialization (Recommended) | Keep current command/domain error codes where already implemented, but emit them through one shared JSON path | ✓ |
| Rename all errors to a new registry | Introduce a new exhaustive error taxonomy in Phase 4 | |
| Collapse everything into generic command failures | Emit only `init_failed`, `ingest_failed`, etc. | |

**User's choice:** `[auto]` Selected preserve-and-normalize.
**Notes:** Safer for compatibility and aligned with the design doc's frozen MVP error table.

---

## Coverage Scope

| Option | Description | Selected |
|--------|-------------|----------|
| Focused regression + temp-repo integration mix (Recommended) | Add thin JSON contract tests plus broader happy/recovery/concurrent-batch temp-repo coverage | ✓ |
| Monolithic single E2E file | Move everything into one giant `test_cli_e2e.py` | |
| Unit tests only | Avoid tmp-repo Git coverage to keep the suite small | |

**User's choice:** `[auto]` Selected focused regression plus temp-repo integration coverage.
**Notes:** Preserves readable test ownership while still covering the product's safety-critical flows.

---

## Orphan Preview Cleanup

| Option | Description | Selected |
|--------|-------------|----------|
| Explicit `polywiki cleanup` command with 30-day default (Recommended) | Let operators delete preview batches older than the documented retention threshold | ✓ |
| Auto-clean during `ingest` | Delete old previews every time a new batch is created | |
| Manual shell cleanup only | Document `find`/`rm` commands and skip a first-class CLI | |

**User's choice:** `[auto]` Selected explicit cleanup command.
**Notes:** Matches the design doc language, keeps preview coexistence intact, and avoids surprise deletions.

---

## Install & Demo Artifacts

| Option | Description | Selected |
|--------|-------------|----------|
| README quickstart + runnable demo script (Recommended) | Ship source-install instructions, JSON examples, and a terminal-first demo script in-repo | ✓ |
| README only | Explain the flow but provide no runnable script | |
| Script only | Assume users will infer install/setup from code | |

**User's choice:** `[auto]` Selected README plus demo script.
**Notes:** Phase 4 success criteria require both onboarding guidance and a reproducible terminal-first demo.

---

## the agent's Discretion

- Exact helper/module names for shared JSON serialization
- Cleanup command option naming as long as the 30-day documented default remains the default
- README structure and demo asset placement inside the repo

## Deferred Ideas

- Cross-batch collision warnings beyond current overwrite behavior
- PyPI packaging, release automation, or CI publishing
- Automatic preview retention policies beyond explicit cleanup
