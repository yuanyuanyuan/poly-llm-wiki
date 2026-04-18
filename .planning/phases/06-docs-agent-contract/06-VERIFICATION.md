---
phase: 06-docs-agent-contract
phase_number: 6
status: passed
verified_at: "2026-04-18T00:00:00+08:00"
requirements: [DOCS-01, DOCS-02, DOCS-03]
plans: [06-01, 06-02, 06-03]
---

# Phase 6 Verification: 文档入口与代理契约

## Verdict

**PASSED** — Phase 6 achieved its goal: a new agent can find the canonical docs entrypoint, understand the tool-vs-instance boundary, and follow a concise runtime contract that points at real rule anchors.

## Requirement Traceability

| Requirement | Status | Evidence |
|-------------|--------|----------|
| DOCS-01 | PASS | `CLAUDE.md` contains the required handbook sections, two-repo model, scene mapping, canonical `docs/` paths, and `wiki/` explicit-confirmation / Git-backed invariants. |
| DOCS-02 | PASS | `AGENTS.md` is now a concise runtime contract and references `rules/meta/01-identity.md`; the referenced rule file exists and is indexed in `rules/README.md` and `rules/CHECKLIST.md`. |
| DOCS-03 | PASS | `docs/README.md` is the documentation landing page; legacy design material now lives under `docs/design/`; the Harness design docs reference `docs/README.md` and `docs/design/`. |

## Plan Completion

| Plan | Status | Summary |
|------|--------|---------|
| 06-01 | PASS | `docs/README.md` added, design docs normalized under `docs/design/`, Harness docs updated. |
| 06-02 | PASS | `CLAUDE.md` added as the detailed project/agent handbook. |
| 06-03 | PASS | `AGENTS.md` refactored into runtime contract; `rules/meta/01-identity.md` added and indexed. |

## Verification Checks

- `rtk rg -n '^# PolyWiki Docs|^## Design|^## Harness|^## Planning|docs/design/|2026-04-17-harness-rules-design-merged.md|RULES-BLINDSPOTS-and-rationale.md' docs/README.md docs/design/README.md`
- `rtk proxy sh -c 'test -d docs/design && test -f docs/design/README.md && find docs/design -maxdepth 2 -type f | sort | sed -n "1,200p"'`
- `rtk proxy sh -c 'test -d docs/design/archive && test -d docs/design/docs/LLM-wiki && echo ok'`
- `rtk rg -n '^# PolyWiki — AI Context|^## Project Identity|^## Two-Repo Model|^## Directory Conventions|^## Development Workflow|^## Scene Mapping|^## Agent Reach Rules|^## Safety Invariants|wiki/.*显式确认|Git-backed' CLAUDE.md`
- `rtk rg -n 'docs/README.md|docs/design/|rules/meta/\*\.md|rules/dev/\*\.md|scripts/harness/|e2eTest/|e2eTestDemoEnv/' CLAUDE.md`
- `rtk rg -n '@/home/stark/.codex/RTK.md|retrieval-led reasoning|# Agent Reach — Usage Rules|## PolyWiki Context|## GSD Workflow|## Identity|## Rule Loading Protocol|## Safety Guardrails|rules/meta/01-identity.md|未知仓库|显式确认' AGENTS.md`
- `rtk proxy sh -c 'test -f AGENTS.md && test -f rules/meta/01-identity.md && echo ok'`
- `rtk rg -n 'poly-llm-wiki|PolyWiki 实例|docs/design/' AGENTS.md CLAUDE.md rules/README.md rules/CHECKLIST.md`

## Issues Encountered

None blocking.

## Notes

- This phase intentionally did not implement the full `rules/` tree or `scripts/harness/` suite; those remain Phase 7 and Phase 8 scope.
- No Git commits were created because this runtime is instructed not to commit unless the user explicitly asks.
