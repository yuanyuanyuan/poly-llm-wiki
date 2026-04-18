---
phase: 07-rules-safety-model
plan: 02
status: completed
completed_at: "2026-04-18T00:00:00+08:00"
requirements: [RULE-01, RULE-02, SAFE-01, SAFE-02, SAFE-03]
---

# 07-02 Summary: Functional Rule Directories

## Completed

- Created the seven functional rule directories: `dev`, `test`, `commit`, `review`, `ops`, `docs`, and `lint`.
- Added initial rule files for each directory with grep-verifiable headings and safety/quality clauses.
- Encoded E2E, demo-env, dogfooding, and instance-repo safety guidance in `rules/test/` and `rules/ops/`.
- Added commit and review rules covering conventional commits, post-action checks, rule audits, and bug root-cause analysis.
- Rewrote `rules/README.md` and `rules/CHECKLIST.md` so they describe the functional directory tree and workflow mapping that now exists on disk.

## Verification

- `rtk find rules -maxdepth 2 -type f | sort`
- `rtk rg -n 'dev/|test/|commit/|review/|ops/|docs/|lint/' rules/README.md`
- `rtk rg -n 'rules/dev/\*\.md|rules/test/\*\.md|rules/commit/\*\.md|rules/review/\*\.md|rules/ops/\*\.md|rules/docs/\*\.md|rules/lint/\*\.md' rules/CHECKLIST.md`
- `rtk rg -n 'Level 1|Level 2|Level 3|wiki/|显式确认|e2eTestDemoEnv/|--json|MUST/NEVER|语义冲突|偶发错误|规则缺陷' rules`

## Deviations from Plan

None - plan executed exactly as written, except commits were intentionally not created because this runtime is instructed not to commit unless the user explicitly asks.
