---
phase: 06-docs-agent-contract
plan: 02
status: completed
completed_at: "2026-04-18T00:00:00+08:00"
requirements: [DOCS-01]
---

# 06-02 Summary: CLAUDE Handbook

## Completed

- Added root-level `CLAUDE.md` as the detailed PolyWiki AI context handbook.
- Covered the required top-level sections: project identity, two-repo model, directory conventions, development workflow, scene mapping, Agent Reach rules, and safety invariants.
- Documented canonical `docs/README.md` and `docs/design/` paths from Plan 06-01.
- Documented the rules-loading order (`rules/meta/*.md` first, task-specific directories next, fallback to `rules/dev/*.md`).
- Preserved the `wiki/` explicit-confirmation and Git-backed recovery invariant.
- Added a `CLAUDE.md` pointer from `docs/README.md`.

## Verification

- `rtk rg -n '^# PolyWiki — AI Context|^## Project Identity|^## Two-Repo Model|^## Directory Conventions|^## Development Workflow|^## Scene Mapping|^## Agent Reach Rules|^## Safety Invariants|wiki/.*显式确认|Git-backed' CLAUDE.md`
- `rtk rg -n 'docs/README.md|docs/design/|rules/meta/\*\.md|rules/dev/\*\.md|scripts/harness/|e2eTest/|e2eTestDemoEnv/' CLAUDE.md`
- `rtk proxy sh -c 'test -f CLAUDE.md && ! grep -q "docs/polywiki-design" CLAUDE.md && echo ok'`
- `rtk rg -n 'CLAUDE.md' docs/README.md`

## Deviations from Plan

None - plan executed exactly as written, except commits were intentionally not created because this runtime is instructed not to commit unless the user explicitly asks.
