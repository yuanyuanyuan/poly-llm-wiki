# 里程碑 v1.1：Harness 规则体系

**状态：** 里程碑完成（2026-04-18）
**阶段：** 6-8
**总计划数：** 已知 10（含 Phase 8 gap closure）

## 概览

PolyWiki v1.1 聚焦为工具仓补齐 Harness 规则体系：通过 `CLAUDE.md` / `AGENTS.md` 明确代理入口与两仓边界，通过 `rules/` 固化元规则与职能规则，通过 `scripts/harness/` 和 git hook 引入确定性预检与硬护栏，从而把安全边界、反馈协议和影响评估沉淀为长期资产。

## 路线图快照：PolyWiki v1.1

PolyWiki 将先建立新的文档入口和代理契约，再补齐规则资产与安全模型，最后实现 `scripts/harness/` 自动化套件与完整验证路径，确保 Harness 体系本身可读、可执行、可校验。

## 阶段

- [x] **Phase 6: 文档入口与代理契约** — 新建 `CLAUDE.md`、重构 `AGENTS.md`，并把 Harness 设计文档收敛到 `docs/` 统一入口。 (completed 2026-04-18)
- [x] **Phase 7: 规则资产与安全模型** — 补齐 `rules/` 目录与元规则 / 职能规则 / phases 映射，固化两仓模型、仲裁机制和影响分级。 (completed 2026-04-18)
- [x] **Phase 8: Harness 脚本与验证护栏** — 实现 `scripts/harness/` 套件、hook 安装器和完整 preflight，验证规则目录与提交边界。 (completed 2026-04-18)

## 阶段详情

### Phase 6: 文档入口与代理契约
**Goal:** 让新代理能够快速理解仓库边界、规则加载协议和安全约束，并将 Harness 文档迁移到统一入口。
**Depends on:** 无（v1.1 首个阶段）
**Requirements:** DOCS-01、DOCS-02、DOCS-03
**UI Prompt:** 无
**Canonical refs:** `.planning/PROJECT.md`、`.planning/REQUIREMENTS.md`、`docs/superpowers/specs/2026-04-17-harness-rules-design-merged.md`、`docs/RULES-BLINDSPOTS-and-rationale.md`
**Success Criteria:**
  1. 新代理在阅读 `CLAUDE.md` 和 `AGENTS.md` 后，能区分工具仓与实例仓，并知道何时需要显式确认。
  2. `AGENTS.md` 以引用规则文件为主，而不是复制大段身份或安全说明。
  3. Harness 设计文档进入 `docs/` 统一入口，内部链接不会悬空。
**Plans:** 3/3 plans complete

### Phase 7: 规则资产与安全模型
**Goal:** 将 Harness 设计中的元规则、职能规则和阶段映射真正落成 `rules/` 资产，并写清仲裁、两仓模型和影响分级。
**Depends on:** Phase 6
**Requirements:** RULE-01、RULE-02、RULE-03、SAFE-01、SAFE-02、SAFE-03
**UI Prompt:** 无
**Canonical refs:** `.planning/PROJECT.md`、`.planning/REQUIREMENTS.md`、`docs/superpowers/specs/2026-04-17-harness-rules-design-merged.md`、`docs/RULES-BLINDSPOTS-and-rationale.md`
**Success Criteria:**
  1. `rules/` 目录包含约定的元规则、职能规则和 `phases/` 骨架，且目录职责清晰。
  2. 未知仓库停止原则、影响分级、冲突仲裁和工具链中立原则都落入对应规则文件。
  3. 规则加载顺序可被新代理稳定复述和执行。
**Plans:** 3/3 plans complete

### Phase 8: Harness 脚本与验证护栏
**Goal:** 实现确定性检查脚本、hook 安装流程和完整 preflight，让 Harness 体系拥有基本自动化护栏。
**Depends on:** Phase 7
**Requirements:** AUTO-01、AUTO-02、AUTO-03、QUAL-01、QUAL-02
**UI Prompt:** 无
**Canonical refs:** `.planning/PROJECT.md`、`.planning/REQUIREMENTS.md`、`docs/superpowers/specs/2026-04-17-harness-rules-design-merged.md`、`docs/RULES-BLINDSPOTS-and-rationale.md`
**Success Criteria:**
  1. `python scripts/harness/run.py --pre <workflow>` 能为开发、测试、提交和规则维护提供确定性检查结果。
  2. `check-commit.py` 和 hook 安装流程能阻断明确禁止的提交边界，并支持带理由的跳过。
  3. `python scripts/harness/run.py --pre all` 能输出清晰的通过 / 失败报告，而不演变成规则引擎。
**Plans:** 4/4 plans complete

## 进度

**执行顺序：**
阶段按数字顺序执行：6 → 7 → 8

| 阶段 | 计划完成 | 状态 | 完成日期 |
|-------|----------------|--------|-----------|
| 6. 文档入口与代理契约 | 3/3 | Complete | 2026-04-18 |
| 7. 规则资产与安全模型 | 3/3 | Complete | 2026-04-18 |
| 8. Harness 脚本与验证护栏 | 4/4 | Complete | 2026-04-18 |

## 里程碑摘要

**关键决策：**

- 使用 `docs/` 作为 Harness 文档统一入口，减少入口分叉。
- 采用 `rules/meta/` + 职能目录 + `rules/phases/` 的规则资产结构，而不是单文件 `scenes/` 或完整规则引擎。
- 采用 `scripts/harness/` 多脚本套件和 pre-commit hook 作为失效保护，但保持“脚本不做智力判断”边界。
- 延续 `wiki/` 显式确认和 Git-backed 恢复不变量，不让 Harness 体系削弱现有产品安全边界。
- 继续沿用整数阶段编号，从第 `6` 阶段开始进入新里程碑。

**待解决问题：**

- `e2eTest/` 与 `tests/` 的规则权重如何在测试规则中表达得足够清晰。
- 影响分级触发器仍是 v1 假设，后续需要基于真实使用数据校准。
- 规则索引是否保持手工维护，还是在后续版本加入自动生成。

**延期问题：**

- 规则 doctest / 语义回归测试
- `rules/CHECKLIST.md` 自动生成
- 结构化 frontmatter 或更强的规则解析能力

---

_当前项目状态见 `.planning/STATE.md`_
