# Phase 2: Ingest Preview Compilation - Research

**Researched:** 2026-04-15
**Domain:** Deterministic raw-file discovery, template suggestion, immutable preview batch writing
**Confidence:** HIGH

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
- `polywiki ingest` accepts a file path or directory path and only compiles `.md`, `.txt`, and `.html` inputs in the MVP.
- Unsupported files are ignored, while `empty_raw` is returned only when no supported inputs remain after filtering.
- Each supported source file is one compilation unit in v1.0: one draft markdown page and one manifest change entry.
- Template suggestion is deterministic only: filename keywords first, then first-10-line keyword boosts constrained by `project.ingest_types`; no LLM inference in the ingest path.
- Generated drafts must use the chosen template’s required H2 sections, seed normalized source text into the first required section, and leave the rest editable.
- HTML support should rely on lightweight text extraction rather than browser rendering or high-fidelity DOM preservation.
- Every ingest run creates a fresh UUIDv4 batch under `.polywiki/preview/<batch-id>/` and never mutates an older batch.
- Each batch must contain editable markdown files under `wiki/` plus a `manifest.json` at the batch root.
- `polywiki ingest --json` must expose `batch_id`, `status`, `preview_path`, `manifest_path`, `files_proposed`, `pages`, and `warnings`.
- Phase 2 tests should lock discovery, suggestion, preview generation, manifest emission, batch immutability, and CLI JSON output.

### the agent's Discretion
- Exact internal module/file organization for ingest services
- Stable wiki filename slugging strategy
- Warning phrasing for ambiguous suggestions

### Deferred Ideas (OUT OF SCOPE)
- Manifest validation, warning enrichment, and repair logic belong to Phase 3.
- Diff, confirm, abort, rollback, and collision handling belong to later phases.
- Multi-file clustering, binary parsing, and LLM-assisted extraction remain out of scope for v1.0.

</user_constraints>

<research_summary>
## Summary

Phase 2 should be built as a deterministic compilation pipeline with three layers: source discovery, heuristic template suggestion, and immutable preview/manifest writing. The safest MVP reuses the Phase 1 CLI/config/template foundation, treats each raw file as one compilation unit, and generates markdown drafts plus manifest entries from one shared proposal model so the CLI report, preview files, and machine-readable manifest stay in sync.

The core implementation risk is not complexity but ambiguity: if discovery, naming, preview rendering, and manifest assembly each invent their own rules, later diff/confirm work will inherit brittle behavior. The practical recommendation is to centralize ingest around a single proposal object per source file, derive both preview markdown and manifest `changes[]` from that object, and keep all heuristics deterministic and inspectable.

**Primary recommendation:** Implement Phase 2 as a service-backed pipeline — `discover_raw_sources()` → `suggest_template()` → `compile_preview_batch()` — with one proposal model feeding both markdown preview files and the frozen `manifest.json` contract.
</research_summary>

<standard_stack>
## Standard Stack

The established libraries/tools for this phase:

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| Python stdlib `pathlib` | Python 3.12+ target | File discovery, directory creation, explicit roots | Matches the repo’s explicit-path pattern from Phase 1 |
| Python stdlib `uuid` | Python 3.12+ target | UUIDv4 batch IDs | Native immutable batch identifiers without extra dependencies |
| Python stdlib `json` | Python 3.12+ target | `manifest.json` emission | Frozen machine-readable contract should use the standard serializer |
| Python stdlib `html.parser` + `html` | Python 3.12+ target | Lightweight HTML-to-text normalization | Sufficient for MVP text extraction without introducing a heavy parser dependency |
| Pydantic | existing dependency | Proposal, manifest, and CLI response models | Keeps ingest contracts aligned with the schema-at-boundary approach |

### Supporting
| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| Typer | existing dependency | `ingest` command surface and typed options | Register the new command beside `init` |
| pytest | existing dependency | Unit and CLI coverage | Verify discovery, preview writing, manifest emission, and immutable batch behavior |
| PyYAML | existing dependency | Reading Phase 1 project rules | Continue using existing config loaders rather than bespoke parsing |

### Alternatives Considered
| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| stdlib HTML extraction | BeautifulSoup4 / `html2text` | Better fidelity, but adds MVP dependency weight without changing the core contract |
| one file → one proposal | multi-document clustering | More ambitious, but introduces hidden grouping logic before the workflow is proven |
| shared proposal model | separate preview/manifest builders with duplicate fields | Simpler to start, but likely to drift and break later diff/apply assumptions |

</standard_stack>

<architecture_patterns>
## Architecture Patterns

### Pattern 1: Proposal-first compilation
**What:** Normalize each supported raw source into one structured proposal object that carries source path, suggested template, target wiki path, title, rendered markdown, and manifest metadata.
**When to use:** Always for Phase 2 so preview files and manifest entries are derived from the same truth source.

### Pattern 2: Deterministic heuristic suggestion
**What:** Apply filename keyword rules first, then boost scores from the first 10 text lines using only template types allowed by `AGENTS.md`.
**When to use:** Template suggestion in the MVP ingest pipeline.

### Pattern 3: Immutable batch materialization
**What:** Create a new `.polywiki/preview/<uuid4>/` directory for every ingest run, write the `wiki/` subtree and `manifest.json`, and leave prior batches untouched.
**When to use:** Every ingest invocation, even if the same source path is re-run.

### Pattern 4: Explicit CLI/service split
**What:** Keep `src/polywiki/commands/ingest.py` thin; discovery, suggestion, preview compilation, and manifest writing belong in `src/polywiki/ingest/`.
**When to use:** Throughout Phase 2 so later diff/confirm commands can reuse ingest artifacts without CLI coupling.

### Anti-Patterns to Avoid
- **Coupling preview generation to later manifest validation:** Phase 2 should emit the frozen contract, not implement Phase 3’s repair logic early.
- **Reusing a mutable preview directory:** Overwriting older batches would violate `INGT-04` and make future diff/confirm flows ambiguous.
- **Scattering naming rules across modules:** Target wiki paths, titles, and manifest entries must come from one proposal model, not parallel ad hoc helpers.

</architecture_patterns>

<dont_hand_roll>
## Don't Hand-Roll

Problems that look simple but already have reliable primitives:

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Batch identifiers | Custom timestamp/random string formats | `uuid.uuid4()` | Native UUIDv4 matches the design doc exactly |
| Recursive supported-file scanning | Manual string-path recursion | `Path.rglob()` with explicit suffix filtering | Clearer and easier to test in temp directories |
| HTML entity handling | Regex-based tag stripping only | `html.parser` / `html.unescape` | More stable text extraction for `.html` inputs |
| Manifest serialization | Hand-built JSON strings | `json.dumps(..., ensure_ascii=False, indent=2)` | Safer frozen-contract output |

**Key insight:** Spend complexity budget on the ingest contract and batch structure, not custom infrastructure.
</dont_hand_roll>

<common_pitfalls>
## Common Pitfalls

### Pitfall 1: Mixing discovery policy with CLI concerns
**What goes wrong:** The `ingest` command decides filtering, scoring, warnings, and output formatting inline.
**How to avoid:** Return structured ingest results from services first, then render human or JSON output in the command layer.

### Pitfall 2: Letting unsupported files fail the whole batch
**What goes wrong:** Directories containing images or PDFs break ingest instead of being safely ignored.
**How to avoid:** Filter by supported suffixes first and raise `empty_raw` only when the supported set is empty.

### Pitfall 3: Divergent preview and manifest logic
**What goes wrong:** Preview markdown says one thing while `manifest.json` says another because they were generated independently.
**How to avoid:** Render both from a shared proposal model.

### Pitfall 4: Reusing or mutating old batches
**What goes wrong:** Later diff/confirm behavior becomes impossible to reason about because multiple ingest runs share one preview directory.
**How to avoid:** Always write a new UUID batch and never mutate a prior batch.

</common_pitfalls>

<code_examples>
## Code Examples

Recommended Phase 2 patterns:

### Immutable batch identifier
```python
from uuid import uuid4

batch_id = str(uuid4())
```

### Supported-file discovery
```python
from pathlib import Path

SUPPORTED_SUFFIXES = {".md", ".txt", ".html"}
paths = [path for path in root.rglob("*") if path.is_file() and path.suffix.lower() in SUPPORTED_SUFFIXES]
```

### Proposal-driven manifest emission
```python
manifest = {
    "version": "0.1",
    "batch_id": batch_id,
    "source_path": str(source_root),
    "generated_at": generated_at,
    "changes": [proposal.to_manifest_change() for proposal in proposals],
    "warnings": warnings,
}
```
</code_examples>

<open_questions>
## Open Questions

1. **Exact wiki filename strategy**
   - What we know: Paths must live under `wiki/` and stay stable for diff/confirm later.
   - Recommendation: Use `{template}_{source_stem}.md` with a slugged `source_stem`; defer collision handling to later phases.

2. **How much source text to seed into the generated draft**
   - What we know: The preview should be editable and traceable to the raw input without LLM dependence.
   - Recommendation: Seed normalized source text into the first required section and leave later sections blank for refinement.

</open_questions>

<sources>
## Sources

### Primary (HIGH confidence)
- `.planning/PROJECT.md` — product promise and local-first constraints
- `.planning/REQUIREMENTS.md` — Phase 2 requirement IDs and contract boundaries
- `.planning/ROADMAP.md` — Phase 2 scope and success criteria
- `.planning/phases/01-foundation-rule-system/01-CONTEXT.md` — inherited CLI/config/template decisions
- `.planning/phases/01-foundation-rule-system/01-RESEARCH.md` — established runtime/package patterns
- `/home/stark/.gstack/projects/projects/root-auto-optimize-20260414-1040-design-20260415-123234.zh.md` — ingest algorithm, manifest contract, preview structure, and JSON response examples

### Secondary (MEDIUM confidence)
- Current codebase under `src/polywiki/` and `tests/` as of 2026-04-15 — confirms existing CLI, schema, and template infrastructure available for reuse

</sources>

<metadata>
## Metadata

- Research mode: retrieval-led from project/design artifacts
- Planning target: Phase 2 execution plans
- No external web research required for this phase because the authoritative product contract is already frozen locally

</metadata>
