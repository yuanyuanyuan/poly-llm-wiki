---
phase: 07-rules-safety-model
status: complete
researched_at: "2026-04-18"
source: inline
---

# Phase 7 Research: 规则资产与安全模型

## Research Complete

Phase 7 is documentation/rules-architecture work, not runtime code. The main implementation risk is not technical feasibility; it is consistency drift across `AGENTS.md`, `CLAUDE.md`, `rules/README.md`, `rules/CHECKLIST.md`, and the actual `rules/` tree.

## Current State

- Phase 6 created `CLAUDE.md`, refactored `AGENTS.md`, added `rules/meta/01-identity.md`, and established `docs/README.md` + `docs/design/`.
- `rules/` currently has only a partial skeleton:
  - `rules/README.md`
  - `rules/CHECKLIST.md`
  - `rules/meta/00-rule-of-rules.md`
  - `rules/meta/01-identity.md`
  - `rules/meta/01-impact-assessment.md`
- The design docs expect a 6-file meta framework and 7 functional directories.
- There is a known numbering conflict: Phase 6 added `01-identity.md` while the old impact file remains `01-impact-assessment.md`. The target design requires impact assessment at `05-impact-assessment.md`.

## Target Rule Tree

From `docs/superpowers/specs/2026-04-17-harness-rules-design-merged.md`, the target Phase 7 tree is:

```text
rules/
├── README.md
├── CHECKLIST.md
├── meta/
│   ├── 00-rule-of-rules.md
│   ├── 01-identity.md
│   ├── 02-safety.md
│   ├── 03-quality.md
│   ├── 04-feedback.md
│   └── 05-impact-assessment.md
├── dev/
│   ├── 00-pre-action.md
│   ├── 01-code-quality.md
│   ├── 02-architecture.md
│   └── 03-cli-contract.md
├── test/
│   ├── 00-test-strategy.md
│   ├── 01-e2e-rules.md
│   └── 02-production-data-e2e.md
├── commit/
│   ├── 00-git-hygiene.md
│   └── 01-conventional-commits.md
├── review/
│   ├── 00-post-action.md
│   ├── 01-rule-audit.md
│   └── 02-bug-root-cause.md
├── ops/
│   ├── 00-wiki-instance-safety.md
│   ├── 01-demo-env-safety.md
│   └── 02-secrets-handling.md
├── docs/
│   ├── 00-doc-hygiene.md
│   └── 01-migration-rules.md
├── lint/
│   └── 00-lint-strategy.md
└── phases/
    ├── README.md
    └── 07-rules-safety-model.md
```

## Planning Implications

### 1. Meta rules must happen first

The rest of the rule tree depends on stable meta paths. Plan 1 should:

- Preserve and expand `00-rule-of-rules.md`.
- Preserve and expand `01-identity.md`.
- Create `02-safety.md`, `03-quality.md`, `04-feedback.md`, `05-impact-assessment.md`.
- Move or replace references from `rules/meta/01-impact-assessment.md` to `rules/meta/05-impact-assessment.md`.
- Update `AGENTS.md`, `CLAUDE.md`, `rules/README.md`, and `rules/CHECKLIST.md` so they no longer point at the old impact file.

### 2. Functional directories should be created as minimal durable assets

The design expects seven functional directories, but Phase 7 should avoid overbuilding a rule engine. Each file should:

- State when it loads.
- State MUST/NEVER-style constraints in natural language.
- Link back to meta rules where helpful.
- Avoid depending on `scripts/harness/` being already implemented.

### 3. Safety content should be split by layer

- `meta/02-safety.md`: universal safety principles, unknown-repo stop, destructive action confirmation.
- `ops/00-wiki-instance-safety.md`: instance repository behavior, `raw/`, `wiki/`, `.polywiki/`.
- `ops/02-secrets-handling.md`: `.env`, API keys, sensitive directories, Level 1/2/3 data handling.
- `meta/05-impact-assessment.md`: escalation thresholds and v1 calibration.
- `meta/00-rule-of-rules.md`: conflict arbitration and toolchain neutrality.

### 4. Phase mapping should be lightweight

`rules/phases/` is a routing aid, not another planning system. The first useful version should include:

- A `README.md` explaining filename mapping to `.planning/phases/`.
- A `07-rules-safety-model.md` file that tells executors modifying `rules/` to update indexes and check `.planning/` drift.

## Risks and Mitigations

| Risk | Mitigation |
|------|------------|
| Duplicate impact files (`01-impact` and `05-impact`) cause agents to load stale rules | Plan 1 must remove or clearly deprecate the old path and update all references to `05-impact-assessment.md`. |
| Creating many rule files with vague prose creates false confidence | Each plan must require grep-verifiable headings and exact safety phrases. |
| Rules reference `scripts/harness/` before Phase 8 | Wording must say scripts are planned for Phase 8 and missing scripts are not blockers in Phase 7. |
| `AGENTS.md` and `CLAUDE.md` drift from rule paths | Final plan must run cross-document consistency checks. |
| Full rule engine creep | Keep Phase 7 to Markdown assets and loading protocol; defer automation to Phase 8. |

## Recommended Plan Split

1. **07-01 Meta rules and safety core** — normalize meta rule paths and encode safety/impact/arbitration.
2. **07-02 Functional rule directories** — create 7 task-specific rule directories and update indexes/checklist.
3. **07-03 Phase mapping and cross-document consistency** — add `rules/phases/` and reconcile `AGENTS.md` / `CLAUDE.md` / docs with final rule paths.

## Verification Strategy

- Use `rg` to verify all expected files exist and contain target headings.
- Use `rg` to verify old canonical references to `rules/meta/01-impact-assessment.md` are gone from active runtime docs.
- Use `find rules -maxdepth 2 -type f | sort` to confirm tree shape.
- Use `rg` across `AGENTS.md`, `CLAUDE.md`, `rules/README.md`, and `rules/CHECKLIST.md` to ensure `rules/meta/05-impact-assessment.md`, `rules/phases/`, `rules/ops/*.md`, and `docs/design/` references agree.

---

*Research completed inline because subagent spawning was not requested in this Codex runtime.*
