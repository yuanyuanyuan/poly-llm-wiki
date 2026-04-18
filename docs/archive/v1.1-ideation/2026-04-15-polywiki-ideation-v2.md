---
date: 2026-04-15
topic: polywiki
focus: /home/stark/.gstack/projects/projects/root-auto-optimize-20260414-1040-design-20260415-123234.zh.md
---

# Ideation: PolyWiki Agent-Native Improvements (v2)

## Codebase Context

**PolyWiki** 是一款面向 AI-native 开发者的 Agent-Native 知识编译器，当前处于纯设计文档阶段（无代码实现）。核心架构基于 2026-04-15 批准的 Agent-Native 设计文档：

- **CLI 优先**：`typer` 构建 CLI，`textual` 构建 TUI，`--json` / MCP 双输出供 Agent 消费
- **Preview-Confirm 仪式**：Agent 只能生成 preview，人类显式确认后才能写入 `wiki/`（系统级强制）
- **纯文件系统存储**（无数据库）：`~/.polywiki/` 全局配置与元模板；`~/polywiki/projects/<name>/{raw, wiki, schema}/` 项目隔离
- **Schema 三级继承**：元模板（`~/.polywiki/meta-templates/`）→ 项目模板（`schema/templates/`）→ `AGENTS.md` 跨切面约束
- **Ingest 流水线**：`raw → triage → classify → extract → preview JSON → [human confirm] → apply → wiki/`

**项目背景**：这是一个个人学习与项目实践的 monorepo，混合了中文学习资料、Claude Skill 和 FastAPI 应用。已有 `autoresearch/` 作为 Agent-native CLI 工具的参考，以及 `.claude/skills/` 下成熟的 skill-as-code 工作流。

---

## Ranked Ideas

### 1. Feedback Shadow Registry
**Description:** 静默记录 preview 中「AI 建议 → 人类最终版本」的完整 diff，积累为项目的私有反馈信号，用于逐步校准 ingest 策略。反馈数据持久化到 `~/.polywiki/feedback/`，不进入 wiki。
**Rationale:** 让 PolyWiki 从无状态工具进化为有记忆的协作者；使用越久，AI 初稿质量越高，人类确认时间持续下降。这是 Agent-native 工具的核心复利机制。
**Downsides:** 需要设计反馈格式和校准机制；可能增加少量 LLM 调用成本；长期积累需要归档策略。
**Confidence:** 92%
**Complexity:** Medium
**Status:** Unexplored

### 2. `--apply-to-preview` / Manifest 反向操作
**Description:** 让 Agent 能够基于 `manifest.json` 的精确描述对 preview 文件做程序化修改（批量重命名、插入链接、修正格式），而不需要重新解析整个 markdown 目录。
**Rationale:** 设计文档把"AI CLI 修改 preview"作为核心创新，但未定义 Agent 如何利用 manifest 执行反向操作。这使 manifest 从只读报告变为可执行契约，释放其全部潜力。
**Downsides:** 需要定义 manifest 的修改语义；与人类手动编辑 preview 的冲突需要处理。
**Confidence:** 88%
**Complexity:** Medium
**Status:** Unexplored

### 3. 交互式 Confirm 模式
**Description:** `polywiki confirm --interactive` 在真正执行 copytree + git commit 前，逐文件询问用户是否应用（y/n/e 编辑/s 跳过），并实时显示每个文件与当前 wiki 的 diff。
**Rationale:** 当前 confirm 是 batch 级别的"全有或全无"，与人类"精修单个文件"的工作流粒度不匹配。交互式确认让人类真正扮演主编角色，降低 batch 中噪声条目拖累高质量条目的风险。
**Downsides:** 增加 TUI 复杂度；批量确认的效率优势被削弱；需要更细粒度的 git commit 策略。
**Confidence:** 86%
**Complexity:** Medium
**Status:** Unexplored

### 4. Living Index
**Description:** 放弃 `index.md` 的全量重写。改为由 PolyWiki 自动维护的轻量索引：记录最近变更、核心概念枢纽和行动项截止日期。每个 wiki 页面自包含其链接摘要，真正的导航由查询和链接图完成。
**Rationale:** 设计文档明确将 `index.md` 在 wiki > 200 页时的全文重写列为未解决问题。此策略让 wiki 规模扩大时维护成本保持恒定而非线性增长。
**Downsides:** 需要重新设计查询/导航体验；人类从列表浏览转向概念图导航需要适应；可能依赖外部工具的链接可视化能力。
**Confidence:** 85%
**Complexity:** Medium
**Status:** Unexplored

### 5. 轻量级 `polywiki query`
**Description:** 不构建外部搜索引擎，而是提供一个基于 `git log` + 文件名/标题/标签 + 简单关键词索引的命令，回答"我们上次讨论 X 是什么时候？"支持 `--json`。
**Rationale:** "查找和引用极其浪费时间"是问题陈述中的核心痛点。设计文档把 query 推迟到 v1.1，但轻量版本无需额外基础设施即可在 MVP 阶段显著缓解痛点。
**Downsides:** 非语义搜索，复杂查询能力有限；未来可能需要迁移到真正的搜索引擎。
**Confidence:** 82%
**Complexity:** Low-Medium
**Status:** Unexplored

### 6. 语义化 Batch 命名 + 唯一活跃批次
**Description:** `ingest` 生成语义化 batch ID（如 `meeting-pricing-550e84`）而非纯 UUID；同时限制任何时候只有一个活跃 preview，`diff` 和 `confirm` 无需 batch-id 参数。
**Rationale:** 当前的长 UUID 交互在终端中极其痛苦，打断心流。唯一活跃批次消除了 orphaned preview 的状态管理复杂度，简化了 90% 的日常使用场景。
**Downsides:** 需要处理命名冲突；失去多 batch 并行能力（但覆盖了绝大多数使用场景）。
**Confidence:** 80%
**Complexity:** Low
**Status:** Unexplored

### 7. Action Item Registry
**Description:** 从所有 ingest 中提取的行动项被抽取到一个轻量级注册表中。`confirm` 时完成的行动项被标记，逾期的被提醒。wiki 页面中仍是 markdown，但注册表追踪生命周期。
**Rationale:** 会议笔记的价值很大程度上在于执行。没有闭环，行动项散落在各 markdown 中迅速被遗忘。随着会议笔记积累，自动追踪"谁、什么时候、完成了吗"的能力成为核心生产力杠杆。
**Downsides:** 需要解析 markdown 中的任务列表格式；状态同步需要 careful 设计；跨项目行动项的归属可能复杂。
**Confidence:** 78%
**Complexity:** Low-Medium
**Status:** Unexplored

---

## Rejection Summary

| # | Idea | Reason Rejected |
|---|------|-----------------|
| 1 | 放弃 Markdown，改用 YAML/JSON 节点 | 与设计文档"编辑器无绑定"的核心价值直接冲突 |
| 2 | 用 SQLite 替代文件系统存储 | 破坏编辑器无关性，增加不必要的基础设施 |
| 3 | Wiki 作为 source of truth | 完全反转 `raw → wiki` 的编译方向，推翻整个流水线设计 |
| 4 | 基于时间的自动衰减确认 | 破坏"阻塞式、同步确认"的核心安全前提 |
| 5 | 用 Git 原生工作流替代 confirm | 设计文档已明确否决 worktree 方案为"过于隆重" |
| 6 | AGENTS.md 直接变为 Python 脚本 | MVP 阶段过于激进，失去结构化规则文件的显式性 |
| 7 | 人类发起 + Agent 精修 | 与"Agent 发起，人类精修"的产品定位直接冲突 |
| 8 | 自动确认低熵变更 | 破坏"任何内容进 Wiki 前必须人类显式确认"的底线 |
| 9 | 内置轻量级抓取器 | 设计文档明确将内容抓取排除在职责边界之外 |
| 10 | Patch 即界面 | 要求编辑 patch 文件，与"标准 markdown 目录"的价值主张相悖 |
| 11 | `polywiki status` / `polywiki doctor` | 常规 DX 改进，每个 CLI 都应该有，不够新颖/结构性 |
| 12 | Preview 目录"热重载" | nice-to-have，但可以通过手动运行 `diff` 替代，非核心杠杆 |
| 13 | 取消 batch-id，改为纯 worktree | 与已选定的 preview 目录模型冲突 |
| 14 | 流式 stdin ingest | 有趣但偏离 MVP 核心路径，可作为后期扩展 |
| 15 | 跨项目模板血缘网络 | 项目数量尚少时价值不显著，属于 v1.1+ 方向 |
| 16 | 项目间知识迁移建议引擎 | 需要多项目 wiki 达到一定规模后才能产生网络效应 |
| 17 | 语义引用自动补全 | 实现复杂度高，与 Living Index 有重叠但不够聚焦 |
| 18 | Schema Evolution Auto-Migration | 高价值但高复杂度，MVP 阶段模板迭代频率尚不确定 |
| 19 | Ingest Quality Prediction Gate | 与"任何 raw note 都值得被处理"的假设冲突，可能误杀创意草稿 |
| 20 | 一键回滚与变更快照 | 已被 Git 原生历史部分覆盖，额外快照层的价值有限 |
| 21 | `polywiki grep` 轻量搜索 | 与第 5 个幸存者"轻量级 query"重复但范围更窄 |
| 22 | 从 Git 历史重建变更谱系 | 属于可观测性增强，非当前核心痛点 |
| 23 | 批量级联确认 | 与"唯一活跃批次"策略冲突，增加状态组合爆炸风险 |
| 24 | 跨 batch 变更合并 | 唯一活跃批次策略使该问题自然消失 |
| 25 | 自动运行 AI CLI 修正 | 增加不可控的 LLM 调用链，与人类精修的边界模糊 |

---

## Session Log

- 2026-04-15: Initial ideation v2 — 40 candidates generated across 4 frames, ~25 after dedupe, 25 rejected with reasons, 7 final survivors after adversarial filtering.
