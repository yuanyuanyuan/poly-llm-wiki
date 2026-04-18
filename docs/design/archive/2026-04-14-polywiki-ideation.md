---
date: 2026-04-14
topic: polywiki
focus: polywiki-design/README.md
---

# Ideation: PolyWiki Design Improvements

## Codebase Context

**PolyWiki** 是一款面向开发者的多 Project LLM-Wiki 管理工具设计方案，核心信条为"人类做主编，LLM 做程序员，终端是编译器，VSCode 是 IDE"。当前处于纯设计文档阶段（无代码实现），核心架构包括：

- **Monorepo 物理隔离**：`projects/<name>/{raw,wiki,schema}/`
- **Schema 分层继承**：`schema-shared/AGENTS-base.md` + 项目级扩展
- **显式跨项目引用**：`[[project::page]]` 语法
- **编译型知识架构**：`ingest` / `query` / `lint` CLI 操作
- **可视化层**：VSCode + Foam 插件

**已有改进方向**（README 第 10 章）：风险模式+patch 工作流、自动生成分歧检查区块、L0-L3 预编译协议提升为 MVP 核心、内置理解验证工作流、`raw/` 自动监听、Git commit 作为知识时间线。

**工程待办**（TODOS.md）：JSON 结构化输出替代 YAML frontmatter、中文 slug 处理、wikilink 验证、token 守卫、gitignore 策略。

**理论基础**（/projects/LLM-wiki/）：编译型架构可降低约 95% token 消耗；规模边界约 100 篇文章（50K-100K tokens）；高风险场景 LLM 应提议补丁而非自动写入。

---

## Ranked Ideas

### 1. Ingest 失败可恢复检查点
**Description:** 如果 `pw ingest` 中途因 LLM API 超时或解析失败而中断，系统保留一个临时检查点，允许用户通过 `pw ingest --resume` 从中断步骤继续，而非重新处理全部文件。
**Rationale:** 大规模 ingest（如一次放入 20 篇论文）失败后的重试成本极高，可能导致用户放弃整理资料。检查点机制保护用户的整理劳动，降低网络不稳定和 LLM 服务波动带来的风险。
**Downsides:** 需要维护状态机和临时状态文件；在并发或文件变更场景下恢复逻辑可能复杂。
**Confidence:** 85%
**Complexity:** Medium
**Status:** Unexplored

### 2. 模板不匹配时的降级生成策略
**Description:** 当某份 raw 资料与项目 schema 的模板要求严重不匹配时（如会议记录模板遇到代码片段），LLM 不强行套用模板，而是生成一个"未分类"页面并提示用户选择更合适的模板或创建新模板。
**Rationale:** 强制模板匹配会导致低质量 wiki 页面和用户的挫败感。承认"这份资料不适合当前模板"比假装整理更有价值，同时能帮助用户逐步完善 schema 覆盖范围。
**Downsides:** 需要定义"不匹配"的判定标准；增加一次额外的 LLM 调用或本地启发式判断。
**Confidence:** 82%
**Complexity:** Low-Medium
**Status:** Unexplored

### 3. Query-First 工作流反转
**Description:** 用户先对 project 提问，CLI 发现知识缺口后，主动提示"需要 ingest 哪些 raw 文件来回答这个问题？"，用户确认后再触发编译。
**Rationale:** 当前设计假设用户知道该 ingest 什么，但真实场景中用户常常是"有问题但不知道资料在哪"。query-first 把 CLI 从被动编译器变成主动知识向导，显著降低使用门槛。
**Downsides:** 需要对现有项目 wiki 和 raw 文件做快速相关性扫描；可能增加 LLM 调用成本；改变了核心交互范式，需要重新设计 CLI 体验。
**Confidence:** 78%
**Complexity:** Medium-High
**Status:** Unexplored

### 4. 共享概念自动上浮 (Shared-Concept Auto-Elevation)
**Description:** 当多个 project 的 wiki 中独立出现相同或高度相似的概念页面时，系统主动提议将其提取到 `shared-wiki/` 并替换原页面为跨项目引用。用户一键确认即可完成"概念合并"。
**Rationale:** 这是多 project 架构的核心网络效应。每个新项目都在为共享知识层做贡献，反过来所有项目都能复用精炼后的共享概念，使知识库从"项目集合"进化为"生态网络"。
**Downsides:** 语义相似度判定可能存在误报；合并操作会影响多个项目的链接结构，需要谨慎的变更管理。
**Confidence:** 80%
**Complexity:** Medium
**Status:** Unexplored

### 5. 原始资料引用热度索引
**Description:** 追踪每个 raw 文件被 wiki 页面引用的次数和深度（直接引用 vs 间接引用 vs 已被新资料取代），生成一份"资料生命力报告"。被高频引用的 raw 文件自动获得更长的保留建议，长期零引用的资料被标记为可归档候选。
**Rationale:** 用户的囤积行为（大量 raw 文件）是知识管理的主要痛点。引用热度让"哪些原始资料真正有价值"从数据中自然浮现，帮助用户优化未来的信息筛选决策。
**Downsides:** 需要维护引用追踪数据；"可归档"建议可能被用户感知为侵扰。
**Confidence:** 75%
**Complexity:** Low
**Status:** Unexplored

### 6. 知识折旧引擎
**Description:** 为 wiki 页面中的时效性主张（如市场数据、技术版本、竞品动态）自动打上"半衰期"标签。系统定期提醒用户哪些页面可能已过时，并在 ingest 新资料时优先对比这些"高折旧"页面。
**Rationale:** 知识库最大的隐性成本不是构建，而是维护。自动折旧标记让维护工作从"全面扫描"变为"精准打击"，且每次新资料的 ingest 都会自动更新折旧状态。
**Downsides:** 识别"时效性主张"需要可靠的 NLP/LLM 判断；半衰期估计可能不准确；频繁的"过时提醒"可能造成通知疲劳。
**Confidence:** 76%
**Complexity:** Medium
**Status:** Unexplored

### 7. LLM 对 `wiki/` 只读，所有写入经草稿层确认
**Description:** 强制要求 LLM 只能写入 `draft/` 或 `.patch` 文件，人类审阅后才能 merge 到 `wiki/`。将 README 10.1 中的高风险 patch 机制泛化为默认工作流，制度性保障 `wiki/` 的权威性。
**Rationale:** "人类做主编"在当前设计中更像是一个信条而非机制。如果 LLM 可以直接改 wiki，主编实际上是在追认 LLM 的决定。草稿层机制把最终编辑权还给了人类，同时统一了高低风险场景的处理逻辑。
**Downsides:** 增加了每次 ingest 的交互步骤；对纯个人/低风险项目可能显得过于保守；需要设计友好的 diff/patch 审阅界面。
**Confidence:** 83%
**Complexity:** Medium
**Status:** Unexplored

---

## Rejection Summary

| # | Idea | Reason Rejected |
|---|------|-----------------|
| 1 | Schema 冲突自动仲裁 | 设计文档阶段过早，MVP 尚无 schema 演进的真实场景 |
| 2 | 查询结果置信度染色 | 实现困难且价值模糊，"新鲜度"和"链接密度"难以可靠量化 |
| 3 | Session Profiles (项目快速切换) | 增量改进，不触及结构性设计问题 |
| 4 | 移除 `raw/` 目录 | 直接否定 Monorepo 隔离的核心设计假设，过于激进 |
| 5 | SQLite 替代文件系统 | 与"VSCode+Foam 可视化"和 Git 可追溯性的核心设计存在张力 |
| 6 | 隐式跨项目链接发现 | README #11 已因"牺牲可控性"排除，新论据不足以推翻 |
| 7 | 自定义 Web UI 替代 Foam | 产品重新框架过大，相当于独立产品方向 |
| 8 | 查询模式训练器 | 偏向交互优化，非结构性设计改进 |
| 9 | 跨项目引用影响图谱 | README #12 已标记为"过于超前"，基础链接尚未实现 |
| 10 | 人类验证信用分 | 游戏化机制，MVP 阶段引入为时过早 |
| 11 | 自动分类法发现 | 与 L0-L3 预编译协议和组织逻辑有重叠，当前优先级更低 |
| 12 | 跨项目"知识债务"市场 | 过于概念化，实现路径不清晰 |

---

## Session Log

- 2026-04-14: Initial ideation — 40 candidates generated across 4 frames, 12 survived first pass, 7 final survivors after adversarial filtering.
