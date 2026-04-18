# 里程碑总览

## ✅ v1.1 Harness 规则体系

**Shipped:** 2026-04-18
**范围：** 3 个阶段 / 10 个计划 / 28 个任务
**Git 范围：** `1ac1934` → `355a358`
**提交数：** 7
**代码变更：** 117 files changed, 15098 insertions(+), 60 deletions(-)
**时间线：** 2026-04-17 15:28 +0800 → 2026-04-18 19:48 +0800

**Delivered：**

- 为工具仓建立了 `docs/README.md`、`docs/design/`、`CLAUDE.md` 和 `AGENTS.md` 组成的统一代理入口。
- 落成 `rules/` canonical 规则资产树，覆盖 6 个元规则、7 个职能目录与 `rules/phases/` 映射。
- 交付 `scripts/harness/` 六件套、clone-local hook 安装器和 `run.py --pre <workflow>` 的确定性 preflight。
- 将 runtime docs drift 纳入 `check-rules.py` 与 `run.py --pre all`，避免文档与实现脱节。
- 完成 Phase 8 的安全复核、UAT 收尾与 v1.1 里程碑审计。

**归档：**

- `.planning/milestones/v1.1-ROADMAP.md`
- `.planning/milestones/v1.1-REQUIREMENTS.md`
- `.planning/milestones/v1.1-MILESTONE-AUDIT.md`

**Known Gaps：**

- 影响分级触发器仍是 v1 假设，后续需要基于真实使用数据校准。
- 规则 doctest / semantic regression、`rules/CHECKLIST.md` 自动生成和更强规则索引能力仍在 backlog。

---

## ✅ v1.0 MVP

**Shipped:** 2026-04-15
**范围：** 5 个阶段 / 14 个计划 / 40 个任务
**Git 范围：** `6dceeab` → `460033f`
**提交数：** 58
**代码变更：** 117 files changed, 10043 insertions(+), 12 deletions(-)
**时间线：** 2026-04-15 18:19 +0800 → 2026-04-15 21:41 +0800

**Delivered：**

- 交付了 schema-driven 的 `init` 初始化、全局/项目规则加载和模板发现。
- 交付了原始笔记到不可变预览批次与 `manifest.json` 的编译管道。
- 交付了 Git 保护的 `manifest` / `diff` / `confirm` / `abort` 审核与应用闭环。
- 交付了稳定的 `--json` 协议、孤儿预览清理和源码安装演示脚本。
- 回填了第 1–4 阶段的正式验证证据，并关闭了 v1.0 里程碑审计阻塞项。

**归档：**

- `.planning/milestones/v1.0-ROADMAP.md`
- `.planning/milestones/v1.0-REQUIREMENTS.md`
- `.planning/milestones/v1.0-MILESTONE-AUDIT.md`

**Known Gaps：**

- 无阻塞发布的已知缺口。
