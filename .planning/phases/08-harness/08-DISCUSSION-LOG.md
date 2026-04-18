# Phase 8: Harness 脚本与验证护栏 - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-04-18T16:08:46+08:00
**Phase:** 08-Harness 脚本与验证护栏
**Areas discussed:** 脚本套件范围、Hook 安装与提交边界、跳过与审计语义、运行策略与报告

---

## 脚本套件范围

| Option | Description | Selected |
|--------|-------------|----------|
| 六件套一次落地 | 一次实现 `check-impact.py`、`check-commit.py`、`check-test.py`、`check-rules.py`、`run.py`、`install-hooks.py` | ✓ |
| 最小四件套 | 只先做 requirement 直接点名的最小脚本集合，剩余脚本后补 | |

**User's choice:** 按建议，六件套一次落地  
**Notes:** 用户回复“不需要聊，按照你建议来处理”。为避免 Phase 8 再拆二次补齐，直接锁定完整脚本套件。

---

## Hook 安装与提交边界

| Option | Description | Selected |
|--------|-------------|----------|
| 只安装 `pre-commit` | 所有检查都挂到单一 hook | |
| 一次安装多个 hook | 保持单命令安装体验，但按职责拆到 `pre-commit` / `commit-msg` 等 hook | ✓ |

**User's choice:** 按建议，一次安装多个 hook  
**Notes:** 这样既保留“一键安装”体验，也避免在 `pre-commit` 中承担 commit message 校验的职责错位。

---

## 跳过与审计语义

| Option | Description | Selected |
|--------|-------------|----------|
| 所有检查都可 `--skip` | 只要写理由就允许绕过 | |
| 仅 advisory 检查可 `--skip` | 跳过需要理由并记录，硬阻断项不可绕过 | ✓ |

**User's choice:** 按建议，仅 advisory 检查可 `--skip`  
**Notes:** `.harness-skip-log` 保留为审计轨迹，而不是硬护栏的豁免名单。

---

## 运行策略与报告

| Option | Description | Selected |
|--------|-------------|----------|
| Fail-fast | 第一处失败即停止执行 | |
| Run-all + 汇总 | 尽量跑完整套检查，统一汇总 pass/fail 结果 | ✓ |

**User's choice:** 按建议，Run-all + 汇总  
**Notes:** 这更符合 `QUAL-02` 的“清晰失败输出”目标，也更利于后续 planning / implementation / review 阶段读取。

---

## the agent's Discretion

- `scripts/harness/` 内部 helper 的拆分方式
- 每个检查器的具体输出格式
- harness 测试文件的命名与拆分粒度

## Deferred Ideas

- 规则 doctest-like 示例 / 语义回归测试
- `rules/CHECKLIST.md` 自动生成或校验
- 结构化 frontmatter、规则索引增强或完整规则引擎
