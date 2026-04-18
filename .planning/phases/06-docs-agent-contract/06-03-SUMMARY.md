---
phase: 06-docs-agent-contract
plan: 03
status: completed
completed_at: "2026-04-18T00:00:00+08:00"
requirements: [DOCS-02]
---

# 06-03 Summary: AGENTS Runtime Contract and Identity Anchor

## Completed

- Rewrote root `AGENTS.md` into a concise runtime contract while preserving RTK, retrieval-led reasoning, Agent Reach rules, PolyWiki Context, and GSD Workflow guidance.
- Added explicit context classification for `poly-llm-wiki` tool仓库, PolyWiki 实例仓库, mixed signals, and 未知仓库.
- Added rule loading, feedback, and safety guardrail protocols while keeping deeper rationale in `CLAUDE.md`.
- Created `rules/meta/01-identity.md` as the identity anchor referenced by `AGENTS.md`.
- Updated `rules/README.md` and `rules/CHECKLIST.md` so the identity anchor is indexed and included in start-work checks.

## Verification

- `rtk proxy sh -c 'test -f AGENTS.md && test -f rules/meta/01-identity.md && echo ok'`
- `rtk rg -n '@/home/stark/.codex/RTK.md|retrieval-led reasoning|# Agent Reach — Usage Rules|## PolyWiki Context|## GSD Workflow|## Identity|## Rule Loading Protocol|## Safety Guardrails|rules/meta/01-identity.md|未知仓库|显式确认' AGENTS.md`
- `rtk rg -n '01-identity.md|工具仓库|实例仓库|AGENTS.md' rules/meta/01-identity.md rules/README.md rules/CHECKLIST.md`
- `rtk rg -n 'poly-llm-wiki|PolyWiki 实例|docs/design/' AGENTS.md CLAUDE.md rules/README.md rules/CHECKLIST.md`

## Deviations from Plan

None - plan executed exactly as written, except commits were intentionally not created because this runtime is instructed not to commit unless the user explicitly asks.
