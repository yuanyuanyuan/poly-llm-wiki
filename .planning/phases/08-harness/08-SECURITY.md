---
phase: 08
slug: harness
status: verified
threats_open: 0
asvs_level: 1
created: 2026-04-18
---

# Phase 08 — Security

> Per-phase security contract: threat register, accepted risks, and audit trail.

---

## Trust Boundaries

| Boundary | Description | Data Crossing |
|----------|-------------|---------------|
| Git worktree → Harness preflight | `check-impact.py`、`check-test.py`、`check-commit.py`、`check-rules.py` 从当前仓库读取变更、规则与文档状态 | diff 路径、删除行数、staged blob 元数据、规则/文档文本 |
| Git hooks → repo-local Python guardrails | `pre-commit` / `commit-msg` shell wrapper 只负责转发到 repo-local Python 脚本 | staged 文件路径、blob 大小、commit subject、skip reason |
| Runtime docs → agent/operator decisions | `AGENTS.md`、`CLAUDE.md`、`docs/RULES-BLINDSPOTS-and-rationale.md` 决定维护者和 agent 的运行时安全边界 | 规则路径、流程说明、已实现 / backlog 状态 |
| Temp git repos → regression tests | Harness 测试在临时 Git 仓库中验证 hook、skip log 和 docs drift，而不污染当前 clone | 模拟 staged state、hook 文件、测试夹具文案 |

---

## Threat Register

| Threat ID | Category | Component | Disposition | Mitigation | Status |
|-----------|----------|-----------|-------------|------------|--------|
| T-08-01 | Tampering | `check-rules.py` | mitigate | 仅执行目录、命名、引用、关键词与 docs health 的固定扫描，不解析语义规则；见 `scripts/harness/check-rules.py`、`tests/test_harness_rules.py` | closed |
| T-08-02 | Tampering | `check-impact.py` | mitigate | 使用与 `rules/meta/05-impact-assessment.md` 对齐的固定阈值字符串与确定性 diff 采集；见 `scripts/harness/check-impact.py`、`tests/test_harness_impact.py` | closed |
| T-08-03 | Repudiation | `run.py` workflow surface | mitigate | 强制统一入口 `run.py --pre <workflow>`，避免分散脚本入口削弱审计面；见 `scripts/harness/run.py`、`tests/test_harness_run.py` | closed |
| T-08-04 | Information Disclosure | `check-commit.py` skip path | mitigate | hard blockers 对 `.env`、实例数据目录和大文件永不接受 skip；见 `scripts/harness/check-commit.py`、`tests/test_harness_commit.py` | closed |
| T-08-05 | Tampering | Git hook lifecycle split | mitigate | 同时安装 `pre-commit` 与 `commit-msg`，避免 staged 文件检查与消息检查混淆；见 `scripts/harness/install-hooks.py`、`tests/test_harness_commit.py` | closed |
| T-08-06 | Tampering | Hook wrapper → Python guardrail link | mitigate | hook 文件只调用 repo-local `python3 scripts/harness/check-commit.py ...`，不内嵌策略逻辑；见 `scripts/harness/install-hooks.py`、`tests/test_harness_commit.py` | closed |
| T-08-07 | Repudiation | `run.py --pre all` aggregate report | mitigate | `all` 始终汇总 `impact -> test -> commit -> rules` 四项检查，并输出 `checks` / `failed_checks` / `summary`；见 `scripts/harness/run.py`、`tests/test_harness_run.py` | closed |
| T-08-08 | Tampering | `check-test.py` scope | mitigate | 仅按 `src/polywiki/` 与 `tests/` 的路径存在性做保守判断，允许显式 skip 但记录日志；见 `scripts/harness/check-test.py`、`tests/test_harness_test.py` | closed |
| T-08-09 | Spoofing | Runtime docs drift | mitigate | `check-rules.py` 现在检测 stale Phase 8 future-work 文案与 Harness 六件套缺失，并通过 `run.py --pre all` 的 `rules` 路径阻断；见 `scripts/harness/check-rules.py`、`tests/test_harness_rules.py`、`tests/test_harness_run.py` | closed |

*Status: open · closed*
*Disposition: mitigate (implementation required) · accept (documented risk) · transfer (third-party)*

---

## Accepted Risks Log

No accepted risks.

---

## Security Audit Trail

| Audit Date | Threats Total | Closed | Open | Run By |
|------------|---------------|--------|------|--------|
| 2026-04-18 | 9 | 9 | 0 | Codex (`gsd-secure-phase`) |

---

## Sign-Off

- [x] All threats have a disposition (mitigate / accept / transfer)
- [x] Accepted risks documented in Accepted Risks Log
- [x] `threats_open: 0` confirmed
- [x] `status: verified` set in frontmatter

**Approval:** verified 2026-04-18
