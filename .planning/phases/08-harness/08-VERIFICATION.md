---
phase: 08-harness
verified: 2026-04-18T11:10:54Z
status: passed
score: 6/6 must-haves verified
re_verification:
  previous_status: gaps_found
  previous_score: 5/6
  gaps_closed:
    - "`python scripts/harness/run.py --pre all` 完整检查 `rules/`、`docs/`、`scripts/harness/` 的健康状态"
  gaps_remaining: []
  regressions: []
---

# Phase 8: Harness 脚本与验证护栏 Verification Report

**Phase Goal:** 实现确定性检查脚本、hook 安装流程和完整 preflight，让 Harness 体系拥有基本自动化护栏。
**Verified:** 2026-04-18T11:10:54Z
**Status:** passed
**Re-verification:** Yes — after gap closure

## Goal Achievement

### Observable Truths

| # | Truth | Status | Evidence |
| --- | --- | --- | --- |
| 1 | `run.py --pre <workflow>` 为 `dev/test/commit/rules` 提供确定性检查入口 | ✓ VERIFIED | `scripts/harness/run.py:13` 定义五种 workflow；`tests/test_harness_run.py:97`、`tests/test_harness_run.py:118`、`tests/test_harness_run.py:139`、`tests/test_harness_run.py:162` 覆盖 `dev/rules/test/commit`；`pytest -q tests/test_harness_impact.py tests/test_harness_commit.py tests/test_harness_test.py tests/test_harness_rules.py tests/test_harness_run.py` 通过并返回 `20 passed` |
| 2 | `check-commit.py` + hook 安装流程能阻断明确禁止的提交边界，并支持带理由的跳过 | ✓ VERIFIED | `scripts/harness/check-commit.py:14`、`scripts/harness/check-commit.py:66`、`scripts/harness/check-commit.py:109`、`scripts/harness/install-hooks.py:11`；`tests/test_harness_commit.py:59`、`tests/test_harness_commit.py:81`、`tests/test_harness_commit.py:96`、`tests/test_harness_commit.py:132` 覆盖 commit-msg、pre-commit、hook 安装和 skip log |
| 3 | `check-rules.py` 只做结构/命名/引用/`MUST` `NEVER` 粗筛，而不变成规则引擎 | ✓ VERIFIED | `scripts/harness/check-rules.py:12`、`scripts/harness/check-rules.py:150`、`scripts/harness/check-rules.py:172` 仍保持静态扫描边界；`scripts/harness/check-rules.py:67`、`scripts/harness/check-rules.py:194` 仅用固定文件列表和固定 pattern 做 docs health；`tests/test_harness_rules.py:85`、`tests/test_harness_rules.py:117` 覆盖 clean/stale 两条路径 |
| 4 | `check-test.py` 提供确定性的 source-vs-test preflight，并支持 reasoned skip logging | ✓ VERIFIED | `scripts/harness/check-test.py:14`、`scripts/harness/check-test.py:65`、`scripts/harness/check-test.py:74`；`tests/test_harness_test.py:53`、`tests/test_harness_test.py:68`、`tests/test_harness_test.py:83`、`tests/test_harness_test.py:108` 覆盖 pass/fail/skip/not_applicable |
| 5 | 运行时文档不再把 Harness 套件描述为“Phase 8 future work”，并保留 doctest / semantic regression backlog | ✓ VERIFIED | `AGENTS.md:83`、`CLAUDE.md:45`、`docs/RULES-BLINDSPOTS-and-rationale.md:12`、`docs/RULES-BLINDSPOTS-and-rationale.md:104`；`python3 scripts/harness/check-rules.py --json` 在真实仓库返回 `stale_docs: []` |
| 6 | `run.py --pre all` 完整检查 `rules/`、`docs/`、`scripts/harness/` 健康状态，并输出清晰聚合报告 | ✓ VERIFIED | `scripts/harness/run.py:18` 仍沿用 `impact -> test -> commit -> rules` 聚合；`scripts/harness/check-rules.py:194`、`scripts/harness/check-rules.py:215`、`scripts/harness/check-rules.py:226` 将 `stale_docs` 与 `missing_harness_scripts` 接入 `rules` 检查失败条件；`tests/test_harness_run.py:183`、`tests/test_harness_run.py:219`、`tests/test_harness_run.py:254` 覆盖完整通过、完整失败、stale docs 失败三条聚合路径；专项回归 `pytest -q tests/test_harness_rules.py -k stale_docs_health_finding` 与 `pytest -q tests/test_harness_run.py -k runtime_docs_are_stale` 均通过 |

**Score:** 6/6 truths verified

### Required Artifacts

| Artifact | Expected | Status | Details |
| --- | --- | --- | --- |
| `scripts/harness/check-impact.py` | Impact preflight | ✓ VERIFIED | 通过 Git diff / untracked files 计算 `impact_level`、`triggers`、`touched_paths`；见 `scripts/harness/check-impact.py:66` |
| `scripts/harness/check-test.py` | Source-vs-test preflight | ✓ VERIFIED | `source_changes` / `test_changes` 与 `.harness-skip-log` 路径完整；见 `scripts/harness/check-test.py:74` |
| `scripts/harness/check-commit.py` | Commit guardrail | ✓ VERIFIED | hard blockers、commit policy、skip log 均为真实数据流；见 `scripts/harness/check-commit.py:118` |
| `scripts/harness/install-hooks.py` | Clone-local hook installer | ✓ VERIFIED | `pre-commit` / `commit-msg` wrapper 写入 `.git/hooks/` 且幂等；见 `scripts/harness/install-hooks.py:11` |
| `scripts/harness/check-rules.py` | Rule-tree + docs health static checker | ✓ VERIFIED | 新增 `DOCS_HEALTH_SCAN_FILES`、`STALE_DOC_PATTERNS`、`EXPECTED_HARNESS_SCRIPTS`，且失败条件接线完成；见 `scripts/harness/check-rules.py:67` |
| `scripts/harness/run.py` | Unified preflight orchestrator | ✓ VERIFIED | `all` 聚合仍是四项，但 `rules` 现在内含 docs/scripts health；见 `scripts/harness/run.py:18` |
| `AGENTS.md` | Runtime contract reflects implemented suite | ✓ VERIFIED | 要求在 harness 存在时用 `python scripts/harness/run.py --pre <workflow>`；见 `AGENTS.md:83` |
| `CLAUDE.md` | Deep context reflects implemented suite | ✓ VERIFIED | 已把 `scripts/harness/` 描述为当前 deterministic preflight and hook suite；见 `CLAUDE.md:45` |
| `docs/RULES-BLINDSPOTS-and-rationale.md` | Drift-free rationale doc | ✓ VERIFIED | 已记录六件套落地与 backlog 边界，无旧的 Phase 8 future-work 漂移文案；见 `docs/RULES-BLINDSPOTS-and-rationale.md:12` |

### Key Link Verification

| From | To | Via | Status | Details |
| --- | --- | --- | --- | --- |
| `scripts/harness/run.py` | `scripts/harness/check-impact.py` | `WORKFLOWS['all']` | ✓ WIRED | `scripts/harness/run.py:18`; 真实仓库 `python3 scripts/harness/run.py --pre all --json` 返回 `impact: passed` |
| `scripts/harness/run.py` | `scripts/harness/check-test.py` | `WORKFLOWS['all']` | ✓ WIRED | `scripts/harness/run.py:20`; 真实仓库 `test: not_applicable`，聚合状态正确 |
| `scripts/harness/run.py` | `scripts/harness/check-commit.py` | `WORKFLOWS['all']` | ✓ WIRED | `scripts/harness/run.py:21`; `tests/test_harness_run.py:219` 证明 `all` 失败时仍保留 `commit` 汇总 |
| `scripts/harness/run.py` | `scripts/harness/check-rules.py` | `WORKFLOWS['all']` | ✓ WIRED | `scripts/harness/run.py:22`; `tests/test_harness_run.py:254` 证明 stale docs 会通过既有 `rules` 聚合路径让 `all` 失败 |
| `scripts/harness/check-rules.py` | runtime docs health | `find_stale_docs()` + `build_payload()` | ✓ WIRED | `scripts/harness/check-rules.py:194` 收集 `stale_docs`，`scripts/harness/check-rules.py:226` 接入失败条件 |
| `scripts/harness/check-rules.py` | harness suite presence | `find_missing_harness_scripts()` + `build_payload()` | ✓ WIRED | `scripts/harness/check-rules.py:215`、`scripts/harness/check-rules.py:227` 接入 `missing_harness_scripts` |
| `scripts/harness/install-hooks.py` | `scripts/harness/check-commit.py` | hook wrapper | ✓ WIRED | `scripts/harness/install-hooks.py:11`; `tests/test_harness_commit.py:96` 验证 wrapper 内容与幂等性 |

### Data-Flow Trace (Level 4)

| Artifact | Data Variable | Source | Produces Real Data | Status |
| --- | --- | --- | --- | --- |
| `scripts/harness/run.py` | `checks` / `summary` / `failed_checks` | 子脚本 JSON 输出 | Yes | ✓ FLOWING |
| `scripts/harness/check-rules.py` | `stale_docs` | `AGENTS.md`、`CLAUDE.md`、`docs/RULES-BLINDSPOTS-and-rationale.md` 的逐行 pattern 扫描 | Yes | ✓ FLOWING |
| `scripts/harness/check-rules.py` | `missing_harness_scripts` | `EXPECTED_HARNESS_SCRIPTS` 的文件存在性检查 | Yes | ✓ FLOWING |
| `scripts/harness/check-commit.py` | `hard_blockers` / `policy_failures` | staged paths、blob size、commit message file | Yes | ✓ FLOWING |
| `scripts/harness/check-test.py` | `source_changes` / `test_changes` | Git diff + untracked file collection | Yes | ✓ FLOWING |

### Behavioral Spot-Checks

| Behavior | Command | Result | Status |
| --- | --- | --- | --- |
| Real repo rules health succeeds | `python3 scripts/harness/check-rules.py --json` | `status: ok`, `stale_docs: []`, `missing_harness_scripts: []` | ✓ PASS |
| Real repo aggregate preflight succeeds | `python3 scripts/harness/run.py --pre all --json` | `status: ok`, `failed_checks: []`, `summary.passed == ["impact", "commit", "rules"]` | ✓ PASS |
| Stale docs regression is enforced | `pytest -q tests/test_harness_rules.py -k stale_docs_health_finding` | `1 passed` | ✓ PASS |
| `run.py --pre all` surfaces stale docs as `rules` failure | `pytest -q tests/test_harness_run.py -k runtime_docs_are_stale` | `1 passed` | ✓ PASS |
| Full harness regression remains green | `pytest -q tests/test_harness_impact.py tests/test_harness_commit.py tests/test_harness_test.py tests/test_harness_rules.py tests/test_harness_run.py` | `20 passed` | ✓ PASS |

### Requirements Coverage

| Requirement | Source Plan | Description | Status | Evidence |
| --- | --- | --- | --- | --- |
| `AUTO-01` | `08-01`, `08-03` | `run.py --pre <workflow>` 提供开发/测试/提交/规则维护前的确定性检查 | ✓ SATISFIED | `scripts/harness/run.py:13`; `tests/test_harness_run.py:97`, `tests/test_harness_run.py:118`, `tests/test_harness_run.py:139`, `tests/test_harness_run.py:162` |
| `AUTO-02` | `08-02` | `check-commit.py` 阻断 secrets、实例数据误提交和其他明确禁止条件 | ✓ SATISFIED | `scripts/harness/check-commit.py:66`; `tests/test_harness_commit.py:81` |
| `AUTO-03` | `08-02` | `install-hooks.py` 一键安装 hook，并在跳过检查时记录原因 | ✓ SATISFIED | `scripts/harness/install-hooks.py:59`; `scripts/harness/check-commit.py:109`; `tests/test_harness_commit.py:96`, `tests/test_harness_commit.py:132` |
| `QUAL-01` | `08-01`, `08-04` | `check-rules.py` 对结构/命名/引用完整性和 `MUST/NEVER` 做无状态粗筛 | ✓ SATISFIED | `scripts/harness/check-rules.py:134`, `scripts/harness/check-rules.py:150`, `scripts/harness/check-rules.py:172`; `tests/test_harness_rules.py:85` |
| `QUAL-02` | `08-03`, `08-04` | `run.py --pre all` 完整检查 `rules/`、`docs/`、`scripts/harness/` 健康状态，并给出清晰失败输出 | ✓ SATISFIED | `scripts/harness/check-rules.py:194`, `scripts/harness/check-rules.py:215`, `scripts/harness/check-rules.py:226`; `tests/test_harness_run.py:254`; `python3 scripts/harness/run.py --pre all --json` |

No orphaned Phase 8 requirements found beyond `AUTO-01` / `AUTO-02` / `AUTO-03` / `QUAL-01` / `QUAL-02`.

### Anti-Patterns Found

| File | Line | Pattern | Severity | Impact |
| --- | --- | --- | --- | --- |
| — | — | No `TODO` / `FIXME` / placeholder / `console.log` stub patterns found in the scanned Phase 8 harness files | ℹ️ Info | No blocker anti-patterns detected |

### Gaps Summary

No remaining gaps. The previous `QUAL-02` failure is closed: runtime-doc drift is now checked by `check-rules.py`, wired into `run.py --pre all` through the existing `rules` aggregation path, and protected by regression tests.

---

_Verified: 2026-04-18T11:10:54Z_  
_Verifier: Claude (gsd-verifier)_
