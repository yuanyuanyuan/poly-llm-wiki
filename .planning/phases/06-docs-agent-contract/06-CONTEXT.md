# Phase 6: 文档入口与代理契约 - Context

**Gathered:** 2026-04-18
**Status:** Ready for planning

<domain>
## Phase Boundary

本阶段只负责建立 PolyWiki 工具仓的文档入口与代理契约：明确 `CLAUDE.md` 与 `AGENTS.md` 的职责边界、统一 Harness 设计文档在 `docs/` 下的归属、保留并重构现有 Agent Reach / PolyWiki / GSD 约束。

本阶段**不**负责完整编写 `rules/` 体系，也**不**负责实现 `scripts/harness/` 自动化脚本；这些分别属于第 7、8 阶段。

</domain>

<decisions>
## Implementation Decisions

### 文档入口划分
- **D-01:** `CLAUDE.md` 是详细版项目上下文与 Harness 使用手册，目标是让新代理一次阅读就理解工具仓 / 实例仓边界、目录约定、规则加载顺序与安全不变量。
- **D-02:** `CLAUDE.md` 必须显式包含 Two-Repo Model、Directory Conventions、Development Workflow、Scene Mapping 和 Safety Invariants 等高层说明，而不是只做链接集合。
- **D-03:** 文档正文以中文为主；命令、文件路径、目录名、标识符保持英文，延续当前仓库文风。

### `AGENTS.md` 契约边界
- **D-04:** `AGENTS.md` 保持“短而硬”的行为契约定位，继续保留现有 `@/home/stark/.codex/RTK.md`、Agent Reach 使用规则、PolyWiki Context 和 GSD Workflow 等高价值约束。
- **D-05:** `AGENTS.md` 应引用详细规则或文档，而不是复制大段背景说明；但在第 6 阶段结束时，不能留下会阻断代理工作的悬空强依赖。
- **D-06:** `AGENTS.md` 必须写清工具仓 / 实例仓 / 未知仓库三种上下文的快速判断法，以及实例仓 / 高风险操作需要显式确认的规则。
- **D-07:** 最终文本保持工具链中立，不把某个特定 AI CLI 的 Skill 路由写成硬依赖；现有有价值的工作流原则保留，但避免把实现细节绑死在单一工具上。

### 文档结构与迁移策略
- **D-08:** `docs/` 是唯一的规范文档根目录；设计文档的长期规范路径是 `docs/design/`，而不是继续维持多个并行别名目录。
- **D-09:** 如果当前仓库同时存在 `docs/polywiki-design/` 与目标中的 `docs/design/` 概念，本阶段需要明确一个规范目标路径，并同步更新内部引用与导航入口。
- **D-10:** Phase 6 需要补一个可发现的 docs 导航入口（例如 `docs/README.md` 或等效索引），让 Harness 设计文档和后续规则文档都能被找到。

### 与后续阶段的边界
- **D-11:** 现有 `rules/` 骨架（`README.md`、`CHECKLIST.md`、`meta/00-rule-of-rules.md`、`meta/01-impact-assessment.md`）视为已有资产，Phase 6 只需保证文档契约与这些骨架兼容，不在本阶段扩写完整规则树。
- **D-12:** 若 `AGENTS.md` 或 `CLAUDE.md` 需要引用未来 Phase 7 才会补齐的规则路径，本阶段最多创建最小锚点或改写为非阻断性引用；完整规则内容依然归 Phase 7。
- **D-13:** `scripts/` 当前只有 `scripts/demo.sh`，因此 Phase 6 只需把 `scripts/harness/` 描述为既有 `scripts/` 的扩展方向，不提前实现脚本细节。

### the agent's Discretion
- `CLAUDE.md` 与 `AGENTS.md` 的精确章节顺序
- docs 导航文件的命名与信息架构
- 是否为未来规则路径创建最小占位锚点，以避免悬空引用

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### 里程碑与需求
- `.planning/PROJECT.md` — 当前里程碑目标、核心价值、双仓边界与已记录关键决策。
- `.planning/REQUIREMENTS.md` — `DOCS-01` 到 `DOCS-03` 的正式需求边界。
- `.planning/ROADMAP.md` — Phase 6 的目标、依赖与成功标准。

### Harness 设计
- `docs/superpowers/specs/2026-04-17-harness-rules-design-merged.md` — 权威合并设计，尤其是 `## 5. CLAUDE.md 与 AGENTS.md 边界` 与 `## 7. 实施范围与后续工作`。
- `docs/RULES-BLINDSPOTS-and-rationale.md` — ADR、Open Questions、Backlog 与工具链中立 / 强制护栏等裁决依据。

### 现有仓库资产
- `AGENTS.md` — 当前已生效的 Agent Reach、PolyWiki Context、GSD Workflow 约束，Phase 6 需要保留其有效内容。
- `rules/README.md` — 现有规则目录哲学与骨架说明。
- `rules/CHECKLIST.md` — 当前工作流映射与规则加载入口。
- `rules/meta/00-rule-of-rules.md` — 现有规则优先与冲突处理原则。
- `rules/meta/01-impact-assessment.md` — 当前影响分级基线。
- `docs/polywiki-design/README.md` — 当前 legacy 设计文档集合入口，迁移时需要处理其去向与链接。

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `AGENTS.md`：已经沉淀了 Agent Reach、PolyWiki Context、GSD Workflow，可作为重构基础，而不是从零改写。
- `rules/README.md`：已有 Harness 规则总览，可为 `CLAUDE.md` / `AGENTS.md` 的措辞提供现成术语。
- `rules/CHECKLIST.md`：已有工作流映射表，可帮助 Phase 6 的“规则加载协议”落地。
- `rules/meta/00-rule-of-rules.md` 与 `rules/meta/01-impact-assessment.md`：已有元规则骨架，说明 Phase 7 是扩展而不是从空目录开始。
- `scripts/demo.sh`：证明 `scripts/` 目录已存在，`scripts/harness/` 应被描述为扩展而非新建根目录。

### Established Patterns
- `.planning/` 文档已经是本仓库阶段决策与路线图的权威来源。
- 仓库文档当前以中文解释 + 英文路径/标识符混写为主，应保持一致。
- 工具仓核心不变量已经明确：`wiki/` 变更需要显式确认与 Git-backed 恢复。

### Integration Points
- 根目录新增 `CLAUDE.md`。
- 根目录原位更新 `AGENTS.md`。
- `docs/` 下补导航入口，并明确 `docs/design/` 作为设计文档规范路径。
- Phase 6 输出应与现有 `rules/` 骨架兼容，同时为 Phase 7 / Phase 8 留出扩展接口。

</code_context>

<specifics>
## Specific Ideas

- 保留现有 `AGENTS.md` 顶部的 `RTK` 引用，不要在 Harness 重构中丢失它。
- Agent Reach 规则是现成高价值内容，应迁移 / 内联保留，而不是只写一句“参见旧 AGENTS.md”。
- `CLAUDE.md` 负责“让新代理 30 秒理解项目”，`AGENTS.md` 负责“约束代理怎么行动”，两者不能写成重复副本。
- docs 迁移要收敛路径，不保留长期并行的 `docs/polywiki-design/` 与 `docs/design/` 双轨状态。

</specifics>

<deferred>
## Deferred Ideas

- 完整的 `rules/meta/` 六文件制与全部职能规则内容补齐 —— Phase 7。
- `scripts/harness/` 套件、`run.py`、`install-hooks.py`、pre-commit 硬护栏实现 —— Phase 8。
- `e2eTest/` 与 `tests/` 的优先级细化、规则索引自动化、规则 doctest / 语义回归测试 —— 后续 phase / backlog。

</deferred>

---

*Phase: 06-docs-agent-contract*
*Context gathered: 2026-04-18*
