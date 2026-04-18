---
phase: 08-harness
plan: 02
subsystem: harness commit guardrails
tags: [harness, git-hooks, commit-safety]
requires: [08-01]
provides: [AUTO-02, AUTO-03]
affects: [scripts/harness, tests]
tech_stack:
  added: [python-stdlib, git-hooks]
  patterns: [subprocess-cli-tests, json-preflight-envelope]
key_files:
  created:
    - scripts/harness/check-commit.py
    - scripts/harness/install-hooks.py
    - tests/test_harness_commit.py
  modified:
    - scripts/harness/run.py
decisions:
  - Commit hard blockers ignore skip requests and do not write skip-log entries for blocked attempts.
  - Hook wrappers use python3 because this execution environment has no python executable.
metrics:
  completed_date: 2026-04-18
  tasks_completed: 3
---

# Phase 08 Plan 02: Commit Guardrails Summary

## 概要

为 Phase 08 Wave 2 落地了提交边界硬护栏和 clone-local Git hook 安装路径：

- 新增 `scripts/harness/check-commit.py`，支持 `pre-commit`、`commit-msg`、`manual` 三种 hook 模式和 `--json` 输出。
- 新增硬阻断：`.env`、`*.pyc`、超过 `1048576` bytes 的 staged blob，以及顶层实例数据根 `raw/`、`.polywiki/`、`wiki/`、`productionData/`。
- 新增 conventional commit message policy：`feat|fix|docs|test|chore`，可通过 `--skip --reason` 跳过并写入 `.harness-skip-log`。
- 新增 `scripts/harness/install-hooks.py`，在目标 Git repo 中幂等写入可执行的 `pre-commit` 与 `commit-msg` hook。
- 扩展 `scripts/harness/run.py --pre commit`，通过同一个 `check-commit.py --hook manual` 路径执行提交预检。
- 新增 `tests/test_harness_commit.py`，用临时 Git repo 和 subprocess 覆盖 commit-msg、pre-commit、skip log、hard blocker 与 hook 安装。

## 修改文件

- `scripts/harness/check-commit.py`
- `scripts/harness/install-hooks.py`
- `scripts/harness/run.py`
- `tests/test_harness_commit.py`

## 验证

- `rg -n "commit-msg-file|\\.harness-skip-log|1048576|raw/|\\.polywiki/|wiki/|productionData/|feat\\|fix\\|docs\\|test\\|chore|--pre commit" scripts/harness/check-commit.py scripts/harness/run.py` → 通过
- `rg -n "Installed hooks:|pre-commit|commit-msg|check-commit.py --hook pre-commit|check-commit.py --hook commit-msg" scripts/harness/install-hooks.py` → 通过
- `rg -n "pre-commit|commit-msg|\\.env|\\.harness-skip-log|check-commit.py --hook pre-commit|check-commit.py --hook commit-msg" tests/test_harness_commit.py` → 通过
- `rg -n "check-commit.py|install-hooks.py|\\.harness-skip-log|pre-commit|commit-msg" scripts/harness tests/test_harness_commit.py` → 通过
- `python3 scripts/harness/run.py --pre commit --json` → 通过，`status: ok`
- `pytest -q tests/test_harness_commit.py` → `4 passed`
- `pytest -q tests/test_harness_commit.py tests/test_harness_run.py` → `7 passed`

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Preserved existing `--pre all` semantics**
- **Found during:** Task 1 verification
- **Issue:** Adding the commit check to `--pre all` broke existing `tests/test_harness_run.py` expectations from 08-01.
- **Fix:** Kept `--pre commit` as a dedicated workflow and left `--pre all` at its existing impact + rules scope.
- **Files modified:** `scripts/harness/run.py`
- **Commit:** Not created per user instruction.

**2. [Rule 3 - Blocking Issue] Hook wrappers use `python3`**
- **Found during:** Task 2 implementation
- **Issue:** The current environment has no `python` executable, as already observed in 08-01 verification.
- **Fix:** Installed hook wrappers call `python3 scripts/harness/check-commit.py ...` while still delegating to the repo-local Python guardrail script.
- **Files modified:** `scripts/harness/install-hooks.py`, `tests/test_harness_commit.py`
- **Commit:** Not created per user instruction.

## Known Stubs

None.

## Threat Flags

None. The new Git hook and staged-file inspection surface is the planned threat surface for 08-02 and is covered by the plan threat model.

## User Constraints Observed

- Did not create git commits.
- Did not update `STATE.md`, `ROADMAP.md`, or `REQUIREMENTS.md`.
- Did not run `scripts/harness/install-hooks.py` in the current repository root, so current `.git/hooks/` was not modified.
- Verified hook installation only through subprocess tests running against temporary Git repositories.

## Self-Check: PASSED

- Created files exist: `scripts/harness/check-commit.py`, `scripts/harness/install-hooks.py`, `tests/test_harness_commit.py`.
- Modified runner exists and supports `--pre commit`: `scripts/harness/run.py`.
- Summary exists: `.planning/phases/08-harness/08-02-SUMMARY.md`.
- Required validations passed.
