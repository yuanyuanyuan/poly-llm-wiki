# Phase 2: Ingest Preview Compilation - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-04-15
**Phase:** 2-Ingest Preview Compilation
**Areas discussed:** Input Discovery & Raw Contract, Draft Shaping, Batch Structure, Output Contract

---

## Input Discovery & Raw Contract

| Option | Description | Selected |
|--------|-------------|----------|
| Strict text-like contract (Recommended) | Only `.md`, `.txt`, and `.html` are compiled; unsupported files are ignored and `empty_raw` is raised only when no supported input remains | ✓ |
| Try all files | Attempt to read every file under the target path, including binaries and unknown extensions | |
| Fail on unsupported files | Abort ingest as soon as any unsupported file is encountered | |

**User's choice:** `[auto]` Selected the strict text-like contract.
**Notes:** Keeps ingest deterministic and aligned with the frozen MVP input contract.

---

## Draft Shaping

| Option | Description | Selected |
|--------|-------------|----------|
| One file → one templated draft (Recommended) | Each supported source file becomes one preview markdown page with required H2 sections and normalized source text seeded into the first section | ✓ |
| Raw passthrough only | Copy raw text into preview files without template scaffolding | |
| Split one file into multiple pages | Allow a single source file to fan out into multiple preview pages during ingest | |

**User's choice:** `[auto]` Selected the one-file-to-one-draft shaping model.
**Notes:** Minimizes hidden logic and makes the first ingest implementation easy to inspect and test.

---

## Batch Structure

| Option | Description | Selected |
|--------|-------------|----------|
| UUIDv4 immutable batch (Recommended) | Every ingest run writes `.polywiki/preview/<batch-id>/wiki/` plus `manifest.json` and never mutates older batches | ✓ |
| Reusable per-source preview | Reuse one preview directory for the same source path | |
| Manifest-only batch | Emit only metadata and defer preview file rendering to another command | |

**User's choice:** `[auto]` Selected immutable UUIDv4 preview batches.
**Notes:** Matches the design doc and keeps future diff/confirm flows simple.

---

## Output Contract

| Option | Description | Selected |
|--------|-------------|----------|
| Stable JSON preview report (Recommended) | `--json` returns batch metadata, generated paths, proposed pages, and warnings; human output stays concise | ✓ |
| Human text only | Optimize the command for terminal output and defer machine-readable output until later | |
| Verbose debug by default | Dump detailed internal scoring and file traces on every run | |

**User's choice:** `[auto]` Selected the stable JSON preview report.
**Notes:** Preserves the AI-agent-friendly CLI contract without forcing noisy human output.

---

## the agent's Discretion

- Internal ingest module boundaries
- Filename slugging details for preview wiki files
- Exact warning wording for ambiguous suggestions

## Deferred Ideas

- Batch-to-batch collision detection
- Manifest repair and validation warnings
- Diff/confirm/abort flows
