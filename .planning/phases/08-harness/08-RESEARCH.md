---
phase: 08-harness
status: complete
researched_at: "2026-04-18"
source: inline
---

# Phase 8 Research: Harness 脚本与验证护栏

## Research Complete

Phase 8 is the first `v1.1` phase that turns the new Harness documents and rule tree into executable Python guardrails. The main risk is not missing product requirements; it is building a mini rule engine or scattering implementation across ad hoc scripts that drift from `rules/`, `AGENTS.md`, and `CLAUDE.md`.

## Current State

- Phase 7 completed the durable Markdown rule assets under `rules/`, plus `rules/phases/`.
- `AGENTS.md` already says that once `scripts/harness/` exists, agents should prefer `python scripts/harness/run.py --pre <workflow>`.
- `CLAUDE.md` and `docs/RULES-BLINDSPOTS-and-rationale.md` still describe `scripts/harness/` as planned rather than implemented.
- The repository currently has only one script, `scripts/demo.sh`, so Phase 8 is an extension of an existing `scripts/` directory, not a new subsystem root.
- Existing CLI and cleanup tests show the repo’s preferred style:
  - subprocess-driven CLI tests under `tests/`
  - temporary Git repositories for safety-critical flows
  - minimal, explicit command modules under `src/polywiki/commands/`

## Key Design Constraints

### 1. Keep scripts deterministic and shallow

`check-rules.py` must stay on the structural side of the boundary: directory existence, filename shape, broken references, and `MUST` / `NEVER` keyword coarse scanning. It must not parse rule semantics, frontmatter, or invent a persistent rules engine.

### 2. Preserve the six-script suite

The design docs and Phase 8 context both lock the suite to:

- `check-impact.py`
- `check-commit.py`
- `check-test.py`
- `check-rules.py`
- `run.py`
- `install-hooks.py`

Plans should treat this as the minimum complete delivery, not as a future backlog.

### 3. Resolve the skip-vs-block conflict by splitting checks

Phase 8 needs both:

- hard blocking of secrets / instance-data / explicit forbidden commit boundaries
- `--skip --reason` support with `.harness-skip-log`

The safest interpretation is:

- **hard blockers are never skippable**
- **policy or advisory checks may be skipped with an explicit reason**

This preserves the user-locked decision that forbidden boundaries cannot be bypassed while still satisfying the roadmap requirement that the harness flow records justified skips.

### 4. Use `run.py` as a thin orchestrator

`run.py` should dispatch named workflows instead of duplicating logic:

- `--pre dev` → impact-focused preflight
- `--pre test` → test-coverage preflight
- `--pre commit` → commit-boundary preflight
- `--pre rules` → rules-tree structural preflight
- `--pre all` → aggregated report across all checks

The runner should aggregate check results and produce a clear pass/fail summary rather than becoming a second implementation layer.

### 5. Reuse existing test and Git patterns

`tests/test_confirm_cli.py` already proves that this repo is comfortable:

- writing temp hook files into `.git/hooks/`
- failing commits on purpose
- verifying rollback/clean working tree semantics

Phase 8 should reuse that style instead of introducing a brand-new test harness.

## Risks and Mitigations

| Risk | Mitigation |
|------|------------|
| `check-rules.py` grows into a rule engine | Keep it limited to structure, naming, refs, and keyword coarse scanning with grep-verifiable outputs |
| hook installation becomes brittle across clones | Make `install-hooks.py` idempotent, repo-root aware, and explicit that hooks are clone-local |
| `--skip` weakens safety guarantees | Allow skip logging only for advisory/policy checks; ignore skip for hard blockers |
| `run.py --pre all` hides failures behind the first exception | Run checks in deterministic order, capture all results, and exit non-zero only after printing a full summary |
| docs drift after scripts land | Reserve the last plan for runtime-doc sync across `AGENTS.md`, `CLAUDE.md`, and `docs/RULES-BLINDSPOTS-and-rationale.md` |

## Recommended Plan Split

1. **08-01 Harness core + deterministic rules/impact checks**
   - Create `scripts/harness/`
   - Implement `check-impact.py`
   - Implement `check-rules.py`
   - Add the first `run.py` slice for `dev` / `rules`
   - Add focused tests for impact/rules output

2. **08-02 Commit guardrails + hook installer**
   - Implement `check-commit.py`
   - Install repo-local `pre-commit` and `commit-msg` hooks with `install-hooks.py`
   - Add tests for hard blockers, skippable policy checks, and idempotent hook installation

3. **08-03 Test preflight + full aggregation + doc sync**
   - Implement `check-test.py`
   - Finish `run.py --pre test|commit|all`
   - Update runtime docs that still describe `scripts/harness/` as future work
   - Add integration tests for aggregated reporting

## Verification Strategy

- Use targeted pytest files under `tests/` instead of a monolithic harness test file.
- Verify hook installers by asserting exact command strings in generated `.git/hooks/pre-commit` and `.git/hooks/commit-msg`.
- Verify `run.py --pre all` through exact JSON keys and exact human-readable summary strings.
- Verify doc sync through `rg` checks that remove phrases like “第 8 阶段计划中的” and “当前仓库不应假定这些脚本已经实现”.

## Sources

### Primary (HIGH confidence)

- `.planning/PROJECT.md`
- `.planning/REQUIREMENTS.md`
- `.planning/ROADMAP.md`
- `.planning/STATE.md`
- `.planning/phases/08-harness/08-CONTEXT.md`
- `.planning/phases/07-rules-safety-model/07-CONTEXT.md`
- `docs/superpowers/specs/2026-04-17-harness-rules-design-merged.md`
- `docs/RULES-BLINDSPOTS-and-rationale.md`
- `AGENTS.md`
- `CLAUDE.md`

### Secondary (MEDIUM confidence)

- `scripts/demo.sh`
- `tests/test_confirm_cli.py`
- `tests/test_cleanup_cli.py`
- `tests/test_json_contracts.py`
- `src/polywiki/cli.py`
- `src/polywiki/commands/cleanup.py`

---

*Research completed inline because subagent spawning was not requested in this Codex runtime.*
