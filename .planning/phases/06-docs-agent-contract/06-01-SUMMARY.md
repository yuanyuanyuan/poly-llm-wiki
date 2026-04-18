---
phase: 06-docs-agent-contract
plan: 01
status: completed
completed_at: "2026-04-18T00:00:00+08:00"
requirements: [DOCS-03]
---

# 06-01 Summary: Docs Entry and Design Path Normalization

## Completed

- Added `docs/README.md` as the repository documentation landing page with Design, Harness, and Planning sections.
- Moved legacy design materials from `docs/polywiki-design/` into the canonical `docs/design/` tree while preserving `archive/` and `docs/LLM-wiki/` substructure.
- Added `docs/design/README.md` as the canonical design-doc entrypoint.
- Replaced the old `docs/polywiki-design/` tree with a deprecated redirect README.
- Updated the two authoritative Harness documents to reference `docs/README.md` and `docs/design/` as the canonical topology.

## Verification

- `rtk rg -n '^# PolyWiki Docs|^## Design|^## Harness|^## Planning|docs/design/|2026-04-17-harness-rules-design-merged.md|RULES-BLINDSPOTS-and-rationale.md' docs/README.md docs/design/README.md`
- `rtk proxy sh -c 'test -d docs/design && test -f docs/design/README.md && find docs/design -maxdepth 2 -type f | sort | sed -n "1,200p"'`
- `rtk proxy sh -c 'test -d docs/design/archive && test -d docs/design/docs/LLM-wiki && echo ok'`
- `rtk rg -n 'docs/design|docs/README.md' docs/superpowers/specs/2026-04-17-harness-rules-design-merged.md docs/RULES-BLINDSPOTS-and-rationale.md`

## Deviations from Plan

None - plan executed exactly as written, except commits were intentionally not created because this runtime is instructed not to commit unless the user explicitly asks.
