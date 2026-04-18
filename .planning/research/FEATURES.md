# Features Research: PolyWiki

## Table Stakes

| Feature | Why it matters | Complexity |
|---------|----------------|------------|
| Project bootstrap with per-project rules | Users need a repeatable starting point before any ingest happens | Medium |
| Ingest text-like inputs from file or directory | Core job-to-be-done starts from raw notes already on disk | Medium |
| Batch-scoped preview workspace | Users need a safe staging area before mutating `wiki/` | High |
| Structured manifest contract | Agents need machine-readable change metadata | High |
| Human-readable diff before apply | Trust depends on understanding what will change | Medium |
| Explicit confirm with dirty-worktree checks | Safety is a non-negotiable product promise | High |
| Abort / rollback workflow | Recovery is mandatory for daily use | High |
| Stable `--json` output | Agents and headless scripts need reliable automation hooks | Medium |

## Differentiators

| Feature | Why it differentiates | Dependency |
|---------|------------------------|------------|
| Editor-agnostic preview as standard markdown | Avoids vendor lock-in and fits SSH / terminal workflows | Preview writer |
| AI CLI writable preview loop | Lets humans use Codex/Claude as editing tools, not just proposal engines | Preview writer + diff |
| `manifest.json` beside preview files | Gives agents exact change intent without reverse-engineering the tree | Manifest pipeline |
| Blocking confirm plus auto-rollback | Turns Git-backed safety into a first-class product behavior | Apply engine + Git integration |
| Global defaults with project overrides | Makes PolyWiki workable across multiple projects without copy-paste setup | Config layer |

## Anti-Features

| Anti-feature | Why to exclude in v1.0 |
|--------------|------------------------|
| Built-in editor UI | Recreates the tool lock-in that PolyWiki is trying to avoid |
| Direct LLM/provider integration | Breaks provider neutrality and expands scope too early |
| Web/PDF/audio ingestion | Pulls the product into ETL territory instead of compiling existing note inputs |
| Real-time sync / collaboration | Adds infrastructure and conflict complexity before core single-user workflow is proven |
| Editor plugins | Better deferred until the CLI contract stabilizes |

## Dependency notes

- `confirm` depends on preview generation, manifest validation, index regeneration, and Git safety.
- JSON contracts depend on stable internal models; design them once and reuse everywhere.
- Cleanup/orphan handling depends on batches being immutable and uniquely identified.
