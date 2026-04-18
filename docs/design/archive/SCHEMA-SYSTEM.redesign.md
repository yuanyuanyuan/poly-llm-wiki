# PolyWiki Schema 系统详细设计（Redesign）

> 本文件是 [`README.redesign.md`](./README.redesign.md) 的 Schema 系统专章，也是 [`ARCHITECTURE.redesign.md`](./ARCHITECTURE.redesign.md) 第四章的完整展开与深化。
>
> 它定义了 PolyWiki 如何将"非结构化资料"编译为"结构化知识"的元规则，是整个系统中最核心的设计文档。

---

## 目录

1. [Schema 系统的核心定位](#一schema-系统的核心定位)
2. [三级 Schema 架构](#二三级-schema-架构)
3. [四大元模板详解](#三四大元模板详解)
4. [引导式 Schema Wizard](#四引导式-schema-wizard)
5. [Schema 演化：检测与提醒](#五schema-演化检测与提醒)
6. [Schema 更新工作流](#六schema-更新工作流)
7. [Schema 版本历史与回滚](#七schema-版本历史与回滚)
8. [Schema 健康度检查](#八schema-健康度检查)
9. [元模板到 Wiki 页面类型的映射](#九元模板到-wiki-页面类型的映射)
10. [设计原理与 rationale](#十设计原理与-rationale)
11. [边界声明](#十一边界声明)
12. [总结](#十二总结)

---

## 一、Schema 系统的核心定位

### 1.1 为什么 Schema 是核心创新？

在 PolyWiki redesign 中，Schema 系统承担了一个关键使命：

> **把"AI 自动整理笔记"变成"AI 在人类的规则下编译知识"。**

原版设计的失败在于：LLM 直接写 `wiki/`，人类只能事后浏览。这导致两个致命问题：
1. **不可验证** —— 你不知道 AI 总结得对不对
2. **不可控** —— AI 可能建你不想要的页面、漏掉关键信息、用错格式

Schema 系统通过三层机制解决这两个问题：

| 问题 | Schema 的解决方案 |
|---|---|
| 规则在哪里说明？ | **三级架构** —— 内置元模板 → 项目级 schema → 全局共享 schema |
| 如何定义规则？ | **引导式 wizard** —— 把规则定义门槛降到几乎为零 |
| 如何判断定义得好不好？ | **自动检测 + 主动提醒** —— 基于历史 ingest 数据持续优化 |

### 1.2 Schema 系统的设计原则

在深入细节之前，先明确四个指导原则：

1. **渐进式精确（Progressive Precision）**
   - 用户不需要一开始就把规则写完美
   - 系统从元模板出发，通过 wizard 生成初版，再通过数据反馈逐步优化

2. **人类主编权（Human Editor-in-Chief）**
   - Schema 是人类意志的编码
   - LLM 只负责在 schema 约束下提取和格式化，不拥有创作自由

3. **可验证性（Verifiability）**
   - 每条规则都必须能被检验是否遵守
   - 每个模板都必须能被评估是否有效

4. **可演化性（Evolvability）**
   - Schema 不是静态配置，而是随知识库一起生长的活文档
   - 系统主动检测变化信号，提醒用户更新 schema

---

## 二、三级 Schema 架构

PolyWiki 的 Schema 系统采用三级分层架构，每一层都有明确的职责边界、用户成本和覆盖范围。

### 2.1 架构全景图

```text
┌─────────────────────────────────────────────────────────────────────┐
│  Level 1: 内置元模板 (Meta-Templates)                               │
│  ─────────────────────────────────────                              │
│  位置:    ~/.polywiki/meta-templates/                               │
│  用户成本: 零（系统内置，不可修改）                                 │
│  数量:    4 个                                                      │
│  内容:    narrative, entity-profile, decision-log, default          │
│  职责:    提供信息组织的"底层模式"，覆盖 90% 以上的文档类型        │
│  设计 rationale: 避免模板爆炸，用抽象覆盖具体                       │
├─────────────────────────────────────────────────────────────────────┤
│  Level 2: 项目级 Schema (Project Schema)                            │
│  ─────────────────────────────────────                              │
│  位置:    projects/<name>/schema/                                   │
│  用户成本: 低（wizard 引导生成，支持渐进调整）                      │
│  内容:    AGENTS.md + templates/*.yaml                              │
│  职责:    把元模板适配到具体项目语境，定义自定义规则                │
│  设计 rationale: 项目语境是规则生效的关键，必须隔离                 │
├─────────────────────────────────────────────────────────────────────┤
│  Level 3: 全局共享 Schema (Shared Schema)                           │
│  ─────────────────────────────────────                              │
│  位置:    ~/.polywiki/schema-shared/                                │
│  用户成本: 中（完整版功能）                                         │
│  内容:    跨项目复用的模板、规则、实体定义                          │
│  职责:    在多项目间建立一致性，减少重复配置                        │
│  设计 rationale: 锁定强度来自网络效应，共享层是 Phase 3 的基石      │
└─────────────────────────────────────────────────────────────────────┘
```

### 2.2 层级间的继承与合并规则

当 ingest 一个文件时，Schema 解析器按以下顺序合并规则：

```
1. 确定元模板（由 classify 决定）
   ↓
2. 加载项目级 template（如果有同名或继承关系）
   ↓
3. 加载全局共享 template（如果项目 schema 声明了 shared 依赖）
   ↓
4. 合并 custom_rules（项目级 > 共享级 > 元模板）
   ↓
5. 生成最终的提取 prompt 和验证规则
```

**合并优先级**：
- 如果规则冲突，**项目级 > 共享级 > 元模板**
- 如果实体定义冲突，**后加载的覆盖先加载的**
- `AGENTS.md` 中的全局规则对所有模板生效

### 2.3 为什么只设计 4 个元模板？

这是经过深思熟虑的约束，而非偷懒：

| 如果元模板太多 | 如果元模板太少 |
|---|---|
| 用户选择困难 | 覆盖不足，fallback 率高 |
| 维护成本高 | 模板过于抽象，难以落地 |
| 容易出现相似模板 | 用户不得不频繁自定义 |

**4 个是经过验证的甜蜜点**：
- `narrative` + `entity-profile` + `decision-log` 覆盖了人类知识生产的三大原型
- `default` 作为兜底， gracefully 处理剩余 10%

> 设计 rationale：模板的数量应该像编程语言的 primitive types 一样少而精，具体的场景通过组合和继承来实现。

---

## 三、四大元模板详解

元模板是 PolyWiki Schema 系统的"原子"。它们不是具体场景的模板，而是**信息组织的底层模式**。理解它们的设计 rationale，是理解整个 Schema 系统的关键。

### 3.1 元模板设计方法论

每个元模板都包含三个核心部分：

1. **元数据**（`name`, `description`, `version`）
2. **提取结构**（`extract`）—— 定义要从文档中提取什么
3. **输出格式**（`output`）—— 定义提取结果如何组织成 wiki 页面

每个 `extract` 项包含：
- `type`: 实体类型标识符（用于链接、索引、验证）
- `label`: 人类可读标签（用于 TUI 展示）
- `prompt`: 给 LLM 的提取指令（直接影响提取质量）
- `required`: 是否必须提取到（布尔值，默认 true）
- `cardinality`: 数量预期（`single` | `multiple` | `auto`）

### 3.2 `narrative` — 叙述型

#### 设计 rationale

人类生产的信息中，最大的一类是"叙述"：文章、报告、论文、博客、新闻、教程。它们的共同结构是：
- 有一个或多个**主题**
- 作者提出**论点**
- 用**证据**支撑论点

`narrative` 模板就是把这个通用结构形式化。

#### 完整定义

```yaml
# ~/.polywiki/meta-templates/narrative.yaml
name: narrative
description: 从叙述性文档中提取主题、论点和证据
version: 1.0.0

extract:
  - type: topic
    label: 主题
    prompt: |
      提取文中讨论的核心主题或概念。
      要求：
      1. 给出主题的一句话定义
      2. 如果文中有多个主题，按重要性排序
      3. 标注每个主题在原文中的大致位置（段落范围）
    required: true
    cardinality: multiple

  - type: claim
    label: 核心论点
    prompt: |
      提取作者的主要论断或观点。
      要求：
      1. 每个论点必须能用一句话概括
      2. 标注支持该论点的证据位置
      3. 如果文中有对论点的反驳或反方观点，一并提取
    required: true
    cardinality: multiple

  - type: evidence
    label: 证据/数据
    prompt: |
      提取支撑论点的事实、数据、案例。
      要求：
      1. 区分事实（可验证）和观点（主观判断）
      2. 标注数据来源（如果有）
      3. 数字类证据必须保留原始数值和单位
    required: false
    cardinality: multiple

output:
  format: markdown
  page_structure:
    - section: "## Summary"
      content: "用 2-3 句话概括文档核心内容"
    - section: "## Topics"
      content: "列出所有 topic，每个 topic 生成一个子页面链接"
    - section: "## Key Claims"
      content: "列出所有 claim，标注支持证据和反方观点"
    - section: "## Evidence"
      content: "整理所有 evidence，按 topic 分组"
    - section: "## Details"
      content: "原始内容的精炼重述，保留关键引用"
```

#### 适用场景

- 行业分析报告
- 技术博客/教程
- 学术论文
- 新闻报道
- 书籍章节摘要

#### 典型输出页面

一个 `narrative` 类型的文档可能生成：
- 1 个主页面（文档摘要）
- N 个 `topic_*.md` 子页面（每个主题一个）
- M 个 `claim_*.md` 子页面（可选，如果论点足够重要）

---

### 3.3 `entity-profile` — 实体型

#### 设计 rationale

第二大类信息是"关于某个东西的描述"：人物介绍、公司分析、产品说明、技术栈文档。它们的共同结构是：
- 有一个核心**实体**
- 实体有**属性**
- 实体与其他实体有**关系**

`entity-profile` 把这个结构形式化，是构建知识图谱的基础。

#### 完整定义

```yaml
# ~/.polywiki/meta-templates/entity-profile.yaml
name: entity-profile
description: 从文档中提取核心实体及其属性和关系
version: 1.0.0

extract:
  - type: entity
    label: 实体
    prompt: |
      提取文中描述的核心实体。
      实体可以是：人、公司、产品、技术、概念、地点、组织。
      要求：
      1. 每个实体给出一句话定义
      2. 区分"主要实体"（文档核心描述对象）和"提及实体"（次要出现）
      3. 为每个实体标注类型（person/company/product/tech/concept/place/org）
    required: true
    cardinality: multiple

  - type: attribute
    label: 属性
    prompt: |
      提取每个实体的关键特征、参数、优缺点。
      要求：
      1. 属性必须与具体实体关联，不能孤立存在
      2. 数字类属性保留原始数值和单位
      3. 优缺点必须标注是"文中观点"还是"客观事实"
    required: true
    cardinality: multiple

  - type: relation
    label: 关系
    prompt: |
      提取实体之间的关系。
      关系类型包括：竞争、合作、替代、依赖、包含、上下级、因果关系。
      要求：
      1. 每个关系必须明确两个实体
      2. 标注关系在原文中的依据
      3. 如果关系是推测性的，必须标注"推测"
    required: false
    cardinality: multiple

output:
  format: markdown
  page_structure:
    - section: "## Summary"
      content: "文档核心实体的总体概述"
    - section: "## Entities"
      content: "列出所有 entity，每个实体生成一个独立页面链接"
    - section: "## Attributes"
      content: "按实体分组整理属性"
    - section: "## Relations"
      content: "用表格或列表展示实体间关系"
    - section: "## Details"
      content: "原始内容的精炼重述"
```

#### 适用场景

- 竞品分析报告
- 公司/产品介绍
- 技术栈评估
- 人物访谈
- 市场调研

#### 典型输出页面

一个 `entity-profile` 类型的文档可能生成：
- 1 个主页面（文档摘要）
- N 个 `entity_*.md` 子页面（每个实体一个，可被其他文档复用链接）
- 1 个 `relation_*.md` 页面（如果关系足够复杂）

---

### 3.4 `decision-log` — 决策型

#### 设计 rationale

第三大类信息是"记录决策过程"：会议纪要、决策记录、变更日志、项目复盘。这类信息的独特价值在于：
- 它回答了"为什么当时这么决定"
- 它为未来的类似决策提供参考
- 它通常包含**可执行的行动项**

`decision-log` 的设计强调**可追溯性**和**可执行性**。

#### 完整定义

```yaml
# ~/.polywiki/meta-templates/decision-log.yaml
name: decision-log
description: 从决策类文档中提取决策、行动项和风险
version: 1.0.0

extract:
  - type: decision
    label: 决策
    prompt: |
      提取明确的决策、结论、方向变更。
      要求：
      1. 每个决策必须包含：决策内容、决策理由、决策时间/背景
      2. 如果有反对意见或备选方案，一并提取
      3. 标注决策的负责人或决策主体
      4. 如果决策涉及数字目标，保留原始数值
    required: true
    cardinality: multiple

  - type: action
    label: 行动项
    prompt: |
      提取所有待办事项或后续行动。
      要求：
      1. 每个行动项必须包含：任务描述、负责人（person）、截止时间（deadline）
      2. 如果负责人不明确，标注"待分配"
      3. 如果截止时间不明确，标注"待确认"
      4. 区分"高优先级"和"一般优先级"（如果原文有暗示）
    required: true
    cardinality: multiple

  - type: risk
    label: 风险/假设
    prompt: |
      提取决策依赖的假设和潜在风险。
      要求：
      1. 区分"假设"（决策成立的前提）和"风险"（可能发生的负面结果）
      2. 标注严重程度：高/中/低
      3. 如果文中有风险应对措施，一并提取
    required: false
    cardinality: multiple

output:
  format: markdown
  page_structure:
    - section: "## Summary"
      content: "会议/决策的总体概述"
    - section: "## Decisions"
      content: "列出所有 decision，每个决策生成一个独立页面"
    - section: "## Action Items"
      content: "用任务列表展示所有 action"
    - section: "## Risks & Assumptions"
      content: "整理 risk 和 assumption"
    - section: "## Details"
      content: "会议/决策过程的详细记录"
```

#### 适用场景

- 会议纪要
- 项目复盘
- 变更日志
- 决策评审记录
- OKR/目标设定会议

#### 典型输出页面

一个 `decision-log` 类型的文档可能生成：
- 1 个主页面（会议/决策摘要）
- N 个 `decision_*.md` 子页面（每个决策一个，可被后续会议引用）
- 1 个 `actions_*.md` 页面（所有行动项的汇总）

---

### 3.5 `default` — 混合兜底

#### 设计 rationale

无论元模板设计得多完善，总会有 10% 左右的文档无法被精确分类：
- 混合类型的文档（既是叙述又是决策记录）
- 过于简短的文档（无法提取结构化实体）
- 格式混乱的文档（扫描件 OCR 结果、聊天记录等）

`default` 模板的设计目标是：** gracefully 降级，不失败**。

#### 完整定义

```yaml
# ~/.polywiki/meta-templates/default.yaml
name: default
description: 通用提取模式，用于无法精确分类或混合类型的文档
version: 1.0.0

extract:
  - type: summary
    label: 摘要
    prompt: |
      给出文档的精炼摘要。
      要求：
      1. 3-5 句话，覆盖文档的核心内容
      2. 如果文档有明确目的（如通知、请求、汇报），在摘要开头说明
      3. 如果文档包含数字、日期、人名等关键信息，确保摘要中体现
    required: true
    cardinality: single

  - type: keyword
    label: 关键词
    prompt: |
      提取文档的关键词或标签。
      要求：
      1. 5-10 个关键词
      2. 关键词应该能帮助用户在未来检索到这篇文档
      3. 优先提取：主题词、实体名、技术术语、动作词
    required: true
    cardinality: multiple

  - type: notable
    label: 值得注意的内容
    prompt: |
      提取文档中任何值得单独记录的内容。
      这可能包括：
      - 重要的数字或数据
      - 明确的时间节点
      - 提到的人名或组织
      - 任何行动请求或待办事项
      - 关键引用或原文摘录
      要求：每条内容标注它在原文中的位置依据。
    required: false
    cardinality: multiple

output:
  format: markdown
  page_structure:
    - section: "## Summary"
      content: "summary 的输出"
    - section: "## Keywords"
      content: "keyword 列表，作为页面标签"
    - section: "## Notable Content"
      content: "notable 列表"
    - section: "## Details"
      content: "原始内容的精炼重述"
```

#### 适用场景

- 格式混乱的文档
- 混合类型的文档
- 过于简短的文档
- 用户明确表示"不需要结构化提取"的文档

#### Fallback 策略

当 `classify` 对某个文档的置信度低于阈值（默认 70%）时，系统自动 fallback 到 `default` 模板。这不是失败，而是一种**安全的设计**。

> 设计 rationale：与其让 AI 在不确定的情况下强行套用某个模板（导致错误提取），不如让它诚实地说"我不确定"，然后用 `default` 做保守提取。这是"可验证性"原则的体现。

---

## 四、引导式 Schema Wizard

Schema 系统的可用性很大程度上取决于"定义规则的门槛"。PolyWiki 通过引导式 wizard 把这个门槛降到几乎为零。

### 4.1 Wizard 的交互流程

`pw project create` 不再是空壳创建，而是一个四步交互式向导：

```bash
$ pw project create work-saas

═══ 创建项目: work-saas ═══

Step 1/4: 你的项目主要处理什么类型的资料？（多选）
  [1] 会议纪要/决策记录
  [2] 竞品分析/市场报告
  [3] 技术文档/论文/教程
  [4] 用户反馈/访谈记录
  [5] 个人笔记/阅读摘要
  [6] 产品需求/设计文档
  [7] 其他（可输入）
  > 选择: 1, 2, 4

Step 2/4: 你最关心从这些资料中提取什么？（多选）
  [a] 决策和待办事项
  [b] 人物/公司/产品信息
  [c] 概念定义和技术原理
  [d] 时间线和里程碑
  [e] 数字指标和数据
  [f] 风险点和假设
  [g] 创意和灵感
  > 选择: a, b, e

Step 3/4: 有没有必须遵守的特殊格式要求？（可选）
  你可以输入自然语言描述，例如：
  - "所有收入数字必须标注货币单位"
  - "竞品分析需要包含功能对比矩阵"
  - "用户反馈必须标注情绪倾向"
  > 输入: 竞品分析需要包含功能对比矩阵；所有用户反馈必须标注情绪倾向

Step 4/4: 确认生成初始 Schema
  系统将基于你的选择生成:
    • AGENTS.md (项目规则宪法)
    • templates/meeting.yaml (继承 decision-log)
    • templates/competitor.yaml (继承 entity-profile + 自定义规则)
    • templates/feedback.yaml (继承 entity-profile + 情绪标注规则)
  
  生成? [Y/n] Y

✅ 项目 work-saas 创建成功！
   位置: ~/polywiki/projects/work-saas/
   下一步: 把资料放入 raw/ 目录，然后运行 `pw ingest work-saas`
```

### 4.2 Wizard 的决策逻辑

Wizard 背后的映射规则如下：

| Step 1 选择 | 推荐的元模板 | 生成的模板文件名 |
|---|---|---|
| 会议纪要/决策记录 | `decision-log` | `meeting.yaml` |
| 竞品分析/市场报告 | `entity-profile` | `competitor.yaml` |
| 技术文档/论文/教程 | `narrative` | `article.yaml` |
| 用户反馈/访谈记录 | `entity-profile` | `feedback.yaml` |
| 个人笔记/阅读摘要 | `narrative` | `note.yaml` |
| 产品需求/设计文档 | `narrative` + `entity-profile` | `prd.yaml` |

Step 2 的选择会影响模板中 `extract` 的优先级和 `required` 设置：
- 如果用户选了 "决策和待办事项"，`decision` 和 `action` 的 `required` 设为 true
- 如果用户选了 "人物/公司/产品信息"，`entity` 的 `required` 设为 true
- 如果用户没选 "风险点和假设"，`risk` 的 `required` 设为 false

Step 3 的输入会被解析为 `custom_rules` 列表，写入对应的模板和 `AGENTS.md`。

### 4.3 生成的 AGENTS.md 示例

```markdown
# AGENTS.md — work-saas 项目规则
# 由 pw project create 向导自动生成
# 最后更新: 2026-04-14

## 项目类型
- 来源类型: 会议纪要, 竞品分析, 用户反馈
- 关注焦点: 决策, 实体信息, 数字指标

## 继承的元模板
- decision-log   (用于会议纪要)
- entity-profile (用于竞品分析、用户反馈)

## 自定义规则
1. [竞品分析] 必须包含"功能对比矩阵"
2. [用户反馈] 必须标注"情绪倾向"（正面/负面/中性）
3. [所有资料] 所有收入/数字指标必须标注货币单位和数据来源
4. [决策记录] 每个决策必须链接到相关的议题页面

## 页面命名约定
- 决策页面: `decision_YYYYMMDD_<topic>.md`
- 行动项页面: `actions_YYYYMMDD.md`
- 竞品页面: `competitor_<name>_YYYYMMDD.md`
- 反馈页面: `feedback_<source>_YYYYMMDD.md`

## 质量阈值
- 规则遵守率: > 80%
- 链接密度: > 0.3
- fallback 到 default 的比率: < 20%
```

### 4.4 生成的项目模板示例

#### `meeting.yaml`

```yaml
# projects/work-saas/schema/templates/meeting.yaml
meta_template: decision-log
name: meeting
description: 会议纪要模板
version: 1.0.0

extract:
  - type: decision
    label: 决策
    prompt: |
      提取会议中的明确决策、结论、方向变更。
      要求：
      1. 每个决策包含决策内容、决策理由、决策背景
      2. 如果有反对意见，一并提取
      3. 标注决策负责人
    required: true
    cardinality: multiple

  - type: action
    label: 行动项
    prompt: |
      提取所有待办事项。
      要求：
      1. 必须包含负责人和截止时间
      2. 负责人不明确时标注"待分配"
      3. 截止时间不明确时标注"待确认"
    required: true
    cardinality: multiple

  - type: risk
    label: 风险
    prompt: |
      提取决策依赖的假设和潜在风险。
      要求：标注严重程度（高/中/低）
    required: false
    cardinality: multiple

custom_rules:
  - "每个决策必须链接到相关的议题页面"
  - "所有收入/数字指标必须标注货币单位和数据来源"
```

#### `competitor.yaml`

```yaml
# projects/work-saas/schema/templates/competitor.yaml
meta_template: entity-profile
name: competitor
description: 竞品分析模板
version: 1.0.0

extract:
  - type: entity
    label: 竞品实体
    prompt: |
      提取竞品公司名称、产品名称，给出一句话定义。
      区分主要竞品和次要提及。
    required: true
    cardinality: multiple

  - type: attribute
    label: 功能/特性
    prompt: |
      提取竞品的功能特性、定价策略、目标用户、优缺点。
      数字类属性保留原始数值和单位。
    required: true
    cardinality: multiple

  - type: relation
    label: 竞争关系
    prompt: |
      提取竞品与我们产品的差异和替代关系。
      标注关系依据，推测性的关系标注"推测"。
    required: true
    cardinality: multiple

custom_rules:
  - "必须以表格形式生成功能对比矩阵（竞品 vs 我们）"
  - "所有价格数字必须标注货币单位和时间"
  - "所有收入/数字指标必须标注货币单位和数据来源"
```

#### `feedback.yaml`

```yaml
# projects/work-saas/schema/templates/feedback.yaml
meta_template: entity-profile
name: feedback
description: 用户反馈模板
version: 1.0.0

extract:
  - type: entity
    label: 相关实体
    prompt: |
      提取反馈中提到的产品功能、用户群体、使用场景。
      给出一句话定义。
    required: true
    cardinality: multiple

  - type: attribute
    label: 反馈属性
    prompt: |
      提取反馈的具体内容、用户痛点、期望改进。
      保留原始引用（如果有）。
    required: true
    cardinality: multiple

  - type: relation
    label: 关联关系
    prompt: |
      提取反馈与产品功能/竞品的关联。
    required: false
    cardinality: multiple

custom_rules:
  - "每条反馈必须标注情绪倾向：正面 / 负面 / 中性 / 混合"
  - "如果反馈包含具体建议，单独列出"
  - "所有收入/数字指标必须标注货币单位和数据来源"
```

---

## 五、Schema 演化：检测与提醒

Schema 不是一次性配置，而是需要随着知识库演化的活文档。PolyWiki 通过后台信号检测，在合适的时机提醒用户优化 schema。

### 5.1 触发提醒的 4 种信号

| 信号标识 | 检测条件 | 系统动作 |
|---|---|---|
| `fallback_rate_high` | 最近 5 次 ingest 中 ≥2 次使用了 `default` 模板 | 建议创建新模板或调整分类规则 |
| `rule_violation` | 最近 5 次 ingest 中规则遵守率 < 80% | 提示规则可能太严格或 prompt 不够清晰 |
| `entity_extraction_low` | 用户经常在 preview 中删除某类实体（≥3 次） | 提示该类实体的定义可能不符合需求 |
| `new_doc_type_detected` | 连续 3+ 个同类文件都 fallback 到 `default` | 提示可能出现了新的文档类型 |

### 5.2 信号检测的详细逻辑

#### `fallback_rate_high`

```python
# 伪代码
recent_ingests = get_last_n_ingests(project, n=5)
default_count = sum(1 for i in recent_ingests if i.template == "default")
if default_count >= 2:
    trigger("fallback_rate_high", {
        "message": f"最近 5 次 ingest 中有 {default_count} 次使用了 default 模板",
        "suggestion": "建议运行 `pw schema refine <project>` 创建新模板或优化分类规则"
    })
```

#### `rule_violation`

```python
recent_ingests = get_last_n_ingests(project, n=5)
violations = []
for ingest in recent_ingests:
    for page in ingest.pages:
        inspection = inspect_page(page)
        violations.extend(inspection.rule_violations)

compliance_rate = 1 - (len(violations) / (len(recent_ingests) * avg_rules_per_page))
if compliance_rate < 0.8:
    trigger("rule_violation", {
        "message": f"最近规则遵守率为 {compliance_rate:.0%}",
        "top_violated_rules": get_top_violations(violations, k=3),
        "suggestion": "建议运行 `pw schema edit <project>` 查看并调整规则"
    })
```

#### `entity_extraction_low`

```python
recent_edits = get_user_preview_edits(project, n=20)
deleted_entities = count_deleted_entities_by_type(recent_edits)
for entity_type, count in deleted_entities.items():
    if count >= 3:
        trigger("entity_extraction_low", {
            "entity_type": entity_type,
            "message": f"最近你删除了 {count} 个 '{entity_type}' 实体",
            "suggestion": "可能原因：定义太宽泛、不符合你的需求、或应该放到其他位置"
        })
```

#### `new_doc_type_detected`

```python
recent_files = get_last_n_raw_files(project, n=10)
unclassified_clusters = cluster_by_content_similarity(recent_files)
for cluster in unclassified_clusters:
    if len(cluster) >= 3 and all(f.template == "default" for f in cluster):
        sample_file = cluster[0]
        trigger("new_doc_type_detected", {
            "message": f"检测到可能的新文档类型（{len(cluster)} 个相似文件）",
            "sample_file": sample_file.path,
            "suggestion": f"建议运行 `pw schema add-template <project> --from-file {sample_file.path}`"
        })
```

### 5.3 提醒示例

#### A. Ingest 后的轻量提示

```bash
[Apply] 已成功更新 wiki。

💡 Schema 优化建议:
   检测到最近 3 次会议纪要中，"风险"实体都被你删除了。
   可能原因: 你的会议通常不讨论风险，或者定义太宽泛。
   → 运行 `pw schema refine work-saas` 来调整
```

#### B. 每周状态简报

```bash
$ pw status work-saas

═══ work-saas 项目状态 ═══

本周 ingest: 7 个文件
Wiki 页面: 42 个
未处理文件: 3 个

⚠️  Schema 建议更新:
   1. "技术方案文档" 连续 3 次触发了 default 模板
      → 建议: `pw schema add-template work-saas --from-file raw/tech_arch_001.md`
   
   2. 规则"所有数字必须标注单位"遵守率 60%
      → 建议: `pw schema edit work-saas` 查看详情
   
   3. "行动项"实体最近被删除了 4 次
      → 建议: `pw schema refine work-saas` 调整提取规则

✅ Schema 健康度: 良好 (72/100)
```

---

## 六、Schema 更新工作流

当系统检测到 schema 需要优化时，用户有三种更新方式。

### 6.1 三种更新方式对比

| 方式 | 命令 | 适用场景 | 用户技能要求 |
|---|---|---|---|
| **对话式修改** | `pw schema refine <project>` | 不知道具体问题，让系统诊断引导 | 初学者友好 |
| **直接编辑** | `pw schema edit <project>` | 高级用户直接改 YAML/MD | 需要理解 schema 语法 |
| **基于示例学习** | `pw schema add-template --from-file <path>` | 出现了新的文档类型 | 中等 |

### 6.2 对话式修改（`pw schema refine`）

这是最适合普通用户的工作流。系统会根据检测到的信号，引导用户一步步调整 schema。

#### 示例：处理 `entity_extraction_low` 信号

```bash
$ pw schema refine work-saas

═══ Schema 优化向导: work-saas ═══

[问题 1/3]
最近 5 次 ingest 中，"风险"实体被你在 preview 中删除了 4 次。
你认为最可能的原因是?
  [1] 我的文档里确实很少提到风险
  [2] "风险"定义太宽泛，提取了太多无关内容
  [3] 风险信息应该放到其他地方（如决策页面里）
  [4] 风险信息对我没用，想完全删除这个实体
  [5] 暂时不想处理

> 选择: 2

[动作]
我已将 "风险" 的提取 prompt 调整为:
  "提取可能严重影响项目进度或决策结果的风险，排除一般执行困难"

测试效果: 已用最近 3 个文档重新提取，是否查看 diff? [Y/n] Y

┌─ Diff Preview ──────────────────────┐
│ 原提取:                              │
│   - 风险: "会议室预定困难" (低)      │
│   - 风险: "第三方 API 延迟不稳定" (高)│
│                                      │
│ 新提取:                              │
│   - 风险: "第三方 API 延迟不稳定" (高)│
│   (已过滤: "会议室预定困难")         │
└──────────────────────────────────────┘

是否应用此修改? [Y/n] Y
✅ 已更新 meeting.yaml 中的 risk 提取规则
```

#### 示例：处理 `fallback_rate_high` 信号

```bash
$ pw schema refine work-saas

═══ Schema 优化向导: work-saas ═══

[诊断]
最近 5 次 ingest 中有 3 次使用了 default 模板。
未匹配的文件类型主要是 "技术方案文档"。

[建议]
系统检测到这些文档的共同特征：
  - 包含架构图描述
  - 包含技术选型对比
  - 包含接口定义

建议创建一个新的模板 `tech-arch.yaml`，继承 narrative 元模板。

是否继续? [Y/n] Y

[生成]
已创建 templates/tech-arch.yaml，包含以下提取规则：
  - 架构组件
  - 技术选型及理由
  - 接口/依赖定义

你可以运行 `pw schema edit work-saas` 进一步调整。
```

### 6.3 直接编辑（`pw schema edit`）

高级用户可以直接编辑 schema 文件。`pw schema edit` 会打开项目级 schema 目录下的所有可编辑文件。

```bash
$ pw schema edit work-saas

正在打开以下文件:
  • schema/AGENTS.md
  • schema/templates/meeting.yaml
  • schema/templates/competitor.yaml
  • schema/templates/feedback.yaml

编辑完成后保存，系统会自动验证 YAML 语法并运行测试。
```

编辑后的自动验证包括：
1. YAML 语法检查
2. 模板字段完整性检查（必填字段是否齐全）
3. 规则冲突检查（custom_rules 之间是否有矛盾）
4. 快速测试（用最近 3 个 raw 文件跑一遍提取，看结果是否合理）

### 6.4 基于示例学习（`pw schema add-template`）

当用户有一个典型的新文档类型时，可以让系统从示例中学习并生成模板。

```bash
$ pw schema add-template work-saas --from-file raw/tech_arch_001.md

═══ 从示例生成模板 ═══
源文件: raw/tech_arch_001.md
分析中...

检测到的文档特征:
  ✓ 包含系统架构描述
  ✓ 包含技术选型对比表格
  ✓ 包含接口/依赖说明
  ✓ 包含性能指标

建议继承的元模板: narrative

生成的模板草案:

---
meta_template: narrative
name: tech-arch
description: 技术方案文档模板

extract:
  - type: topic
    label: 架构主题
    prompt: "提取技术方案的核心主题，如系统重构、新服务引入等"
  - type: claim
    label: 技术决策
    prompt: "提取技术选型决策及理由，包含备选方案和排除原因"
  - type: evidence
    label: 性能/数据指标
    prompt: "提取方案中的性能指标、容量规划、测试结果等数字证据"

custom_rules:
  - "必须包含架构图的文字描述"
  - "技术选型必须列出备选方案和排除原因"

---

是否保存为 templates/tech-arch.yaml? [Y/n] Y
✅ 已保存。建议用 `pw ingest work-saas --files raw/tech_arch_001.md` 测试效果。
```

---

## 七、Schema 版本历史与回滚

Schema 的每次修改都应该可追踪、可回滚。PolyWiki 通过自动 git commit 实现这一点。

### 7.1 自动版本控制

当用户通过任何方式修改 schema 时，系统自动执行：

```bash
git add projects/work-saas/schema/
git commit -m "schema(work-saas): <修改摘要>"
```

修改摘要由系统自动生成，例如：
- `schema(work-saas): wizard 生成初始模板`
- `schema(work-saas): 调整 meeting.yaml 的 risk 提取规则`
- `schema(work-saas): 新增 tech-arch 模板`
- `schema(work-saas): 删除 feedback.yaml 中的 emotion 规则`

### 7.2 查看历史

```bash
$ pw schema history work-saas

═══ Schema 修改历史: work-saas ═══

2026-04-14 14:32  创建了 competitor 模板 (向导生成)
                  作者: 幽浮喵
                  变更: +AGENTS.md, +templates/meeting.yaml, +templates/competitor.yaml, +templates/feedback.yaml

2026-04-16 09:15  修改了 meeting 模板的 action 规则
                  作者: 幽浮喵
                  变更: templates/meeting.yaml
                  摘要: 将 action 的截止时间要求从"必须"改为"如有则提取"

2026-04-18 11:20  删除了 risk 实体，合并到 decision 中
                  作者: 幽浮喵
                  变更: templates/meeting.yaml, AGENTS.md
                  摘要: 根据用户反馈，会议文档中风险信息较少，合并到 decision 实体中
```

### 7.3 回滚操作

```bash
# 回滚到指定版本
$ pw schema rollback work-saas --to 2026-04-16-0915

⚠️  即将回滚 schema 到 2026-04-16 09:15 的状态。
   当前 wiki 页面不会受影响，但后续 ingest 将使用旧版 schema。
   是否继续? [y/N] y

✅ 已回滚。
   建议运行 `pw schema check work-saas` 验证回滚后的 schema 健康度。
```

> 设计 rationale：Schema 回滚只影响未来的 ingest，不影响已有的 wiki 页面。这是"人类主编权"原则的体现——已经确认的内容不应该因为规则变化而被自动修改。

---

## 八、Schema 健康度检查

`pw schema check <project>` 是评估 schema 质量的量化工具。它基于历史 ingest 数据，输出一份全面的健康报告。

### 8.1 健康报告示例

```bash
$ pw schema check work-saas

═══ Schema 健康报告: work-saas ═══
报告周期: 最近 30 天 (25 次 ingest)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
模板使用情况
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
模板覆盖率:        100%  (3/3 个模板被使用过)
Fallback 率:        8%   (最近 25 次 ingest 中 2 次用了 default)
  → 建议: 为 "技术方案文档" 创建专门模板

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
实体提取质量
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
实体提取成功率:    94%  (47/50 个预期实体被正确提取)
遗漏实体:          3 个
  → "metric_Q2_revenue" 未提取 (原因: 缺少时间范围标注)
  → "competitor_X_feature" 未提取 (原因: 被识别为普通属性而非实体)
  → "decision_pricing_change" 未提取 (原因: 决策表述不够明确)

用户修正率:        12%  (6/50 个实体在 preview 中被修改)
  主要修正类型:
    - 删除无关实体: 4 次
    - 修改实体标签: 2 次

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
规则遵守情况
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
规则总数:          5 条
平均遵守率:        87%

  ✅ "标注货币单位"        96% (24/25)
  ✅ "每个决策链接议题"    92% (23/25)
  ✅ "行动项包含负责人"    88% (22/25)
  ⚠️  "包含功能矩阵"        67% (2/3)
     → 违规页面: wiki/competitor_b_20260410.md
     → 原因: 该竞品资料中缺少功能列表，无法生成矩阵
  ❌ "反馈标注情绪倾向"    60% (3/5)
     → 违规页面: wiki/feedback_user_c_20260412.md, wiki/feedback_support_d_20260413.md
     → 原因: 部分反馈内容过于简短，难以判断情绪

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
链接网络健康
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
平均链接密度:      0.42  (健康)
孤立页面:          1 个 (wiki/actions_20260410.md)
断链:              0 个

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
综合评分
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Schema 健康度:     82/100  (良好)

建议优化项（按优先级排序）:
  1. [高] 为技术方案文档创建专门模板，降低 fallback 率
  2. [中] 调整 "情绪倾向" 规则的 prompt，使其能处理简短反馈
  3. [低] 检查孤立页面 actions_20260410.md，补充入站链接
```

### 8.2 评判指标的数学定义

| 指标 | 符号 | 计算方式 | 健康阈值 | 设计 rationale |
|---|---|---|---|---|
| 模板覆盖率 | $C_{tpl}$ | $\frac{\text{有专门模板的文件类型数}}{\text{总文件类型数}}$ | > 80% | 高覆盖率意味着大多数文档都有针对性的提取规则 |
| Fallback 率 | $R_{fb}$ | $\frac{\text{使用 default 的 ingest 次数}}{\text{总 ingest 次数}}$ | < 20% | 过高的 fallback 率说明分类系统失效 |
| 实体提取成功率 | $S_{ext}$ | $\frac{\text{用户确认的实体数}}{\text{LLM 提取的实体总数}}$ | > 85% | 低于阈值说明 prompt 不够清晰或实体定义不符合需求 |
| 规则遵守率 | $R_{rule}$ | $\frac{\text{通过 inspect 的页面数}}{\text{总页面数}}$ | > 80% | 规则太严格或 prompt 不够清晰都会导致低遵守率 |
| 链接密度 | $D_{link}$ | $\frac{\text{页面内双向链接数}}{\text{页面总段落数}}$ | > 0.3 | 链接密度是知识网络"活性"的代理指标 |
| 用户修正率 | $R_{edit}$ | $\frac{\text{preview 中被修改的实体数}}{\text{提取的实体总数}}$ | < 15% | 过高的修正率说明 schema 与用户期望存在系统性偏差 |

### 8.3 健康度综合评分公式

```
Schema Health Score = 
  20 * C_tpl +
  20 * (1 - R_fb) +
  20 * S_ext +
  20 * R_rule +
  10 * min(D_link / 0.3, 1) +
  10 * max(0, 1 - R_edit / 0.15)
```

评分解释：
- 90-100：优秀，schema 与项目高度匹配
- 80-89：良好，有少量优化空间
- 70-79：一般，建议优先处理高优先级问题
- 60-69：较差，schema 可能需要结构性调整
- < 60：严重不匹配，建议重新运行 wizard 或大幅重构

---

## 九、元模板到 Wiki 页面类型的映射

元模板不仅决定了提取规则，还决定了 wiki 页面的组织方式。以下是四大元模板到 wiki 页面类型的完整映射关系。

### 9.1 映射关系图

```text
┌─────────────────────────────────────────────────────────────────────────┐
│                         Meta-Template                                   │
│                         (信息组织模式)                                   │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│   ┌─────────────┐        ┌─────────────┐        ┌─────────────┐        │
│   │  narrative  │        │entity-profile│        │ decision-log│        │
│   │   叙述型     │        │   实体型     │        │   决策型     │        │
│   └──────┬──────┘        └──────┬──────┘        └──────┬──────┘        │
│          │                      │                      │               │
│          ▼                      ▼                      ▼               │
│   ┌─────────────┐        ┌─────────────┐        ┌─────────────┐        │
│   │  topic_*.md │        │ entity_*.md │        │decision_*.md│        │
│   │  claim_*.md │        │ relation_*.md│       │actions_*.md │        │
│   │  (主页面)   │        │  (主页面)   │        │  (主页面)   │        │
│   └─────────────┘        └─────────────┘        └─────────────┘        │
│                                                                         │
│   ┌─────────────────────────────────────────────────────────────┐      │
│   │                      default                                │      │
│   │                    (混合兜底)                                │      │
│   └────────────────────────┬────────────────────────────────────┘      │
│                            ▼                                           │
│                    ┌─────────────┐                                     │
│                    │  note_*.md  │                                     │
│                    │  (主页面)   │                                     │
│                    └─────────────┘                                     │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         Wiki Page Types                                 │
│                         (页面类型标签)                                   │
├─────────────────────────────────────────────────────────────────────────┤
│  #topic    #claim    #entity    #decision    #action    #note          │
│  用于索引、过滤、query 时的类型识别                                       │
└─────────────────────────────────────────────────────────────────────────┘
```

### 9.2 映射表

| 元模板 | 生成的页面类型标签 | 典型页面文件名 | 页面间关系 |
|---|---|---|---|
| `narrative` | `#topic`, `#claim`, `#evidence` | `topic_*.md`, `claim_*.md`, `article_*.md` | topic ← claim ← evidence（层级引用） |
| `entity-profile` | `#entity`, `#attribute`, `#relation` | `entity_*.md`, `competitor_*.md`, `product_*.md` | entity ↔ entity（双向链接），attribute 依附于 entity |
| `decision-log` | `#decision`, `#action`, `#risk` | `decision_*.md`, `actions_*.md`, `meeting_*.md` | decision → action（决策驱动行动），decision ← risk（风险影响决策） |
| `default` | `#note`, `#keyword` | `note_*.md`, `raw_*.md` | 以 keyword 标签为中心组织，链接关系较松散 |

### 9.3 跨元模板的链接规则

不同元模板生成的页面之间也可以建立链接。系统鼓励以下跨类型链接：

| 源页面类型 | 目标页面类型 | 链接场景 |
|---|---|---|
| `#decision` (decision-log) | `#claim` (narrative) | 决策基于某篇报告中的分析结论 |
| `#entity` (entity-profile) | `#topic` (narrative) | 实体是某篇文章的核心讨论对象 |
| `#action` (decision-log) | `#entity` (entity-profile) | 行动项涉及某个产品/技术的改进 |
| `#claim` (narrative) | `#entity` (entity-profile) | 论点涉及某个公司/产品的评价 |
| `#risk` (decision-log) | `#entity` (entity-profile) | 风险与某个竞争对手/技术相关 |

> 设计 rationale：知识网络的价值不在于页面数量，而在于页面之间的连接密度和语义相关性。元模板到页面类型的映射确保了链接的"可预期性"，而跨类型链接规则则鼓励知识的有机生长。

---

## 十、设计原理与 rationale

Schema 系统的每一个设计选择背后都有明确的 rationale。本节集中阐述最核心的设计决策及其原因。

### 10.1 为什么用 YAML 而不是 JSON/TOML？

| 格式 | 优点 | 缺点 | 结论 |
|---|---|---|---|
| JSON | 解析简单 | 不支持注释，多行字符串痛苦 | ❌ 不适合人类编写规则 |
| TOML | 简洁 | 嵌套结构表达力弱 | ❌ 不适合复杂的 extract 定义 |
| YAML | 支持注释，多行字符串友好，嵌套清晰 | 解析稍复杂 | ✅ 最适合 prompt 和规则定义 |

Prompt 工程是 Schema 系统的核心，而 YAML 的多行字符串（`|` 和 `>`）让 prompt 的可读性大大提升。

### 10.2 为什么把 prompt 放在 schema 里而不是代码里？

这是"人类主编权"原则的关键体现：
- **Prompt 在代码里** = 只有开发者能改，用户只能被动接受
- **Prompt 在 schema 里** = 用户可以直接调整提取规则，无需修改代码

这也使得 PolyWiki 成为一个"可编程的知识编译器"：schema 是程序，ingest 是编译过程，wiki 是输出。

### 10.3 为什么元模板只有 4 个？

4 不是随意选的数字，而是基于对人类知识生产模式的抽象：

1. **narrative** 覆盖"论证型"知识（论文、报告、文章）
2. **entity-profile** 覆盖"描述型"知识（人物、公司、产品）
3. **decision-log** 覆盖"行动型"知识（会议、决策、复盘）
4. **default** 覆盖剩余所有情况

这三大模式对应了亚里士多德的修辞学三分法：
- Ethos（人格诉求）→ entity-profile
- Logos（逻辑诉求）→ narrative
- Pathos（情感诉求）→ 虽然不完全对应，但 decision-log 中的 risk 和 action 涉及人的判断和动机

> 当然，这不是严格的学术对应，但它说明了 3+1 的结构具有深刻的认知基础。

### 10.4 为什么强调"可演化性"？

因为 LLM 的能力在快速演进，用户的知识库也在不断增长。一个静态的 schema 系统会在几个月内变得过时。

PolyWiki 的演化机制确保了：
- 系统能从用户的 preview 编辑中学习
- 系统能检测新出现的文档类型
- 规则的质量能被量化评估
- 用户有低成本的更新路径（wizard、refine、add-template）

### 10.5 为什么 Schema 回滚不影响已有 wiki？

这是"可验证性"和"人类主编权"的共同要求：
- 已经经过人类 confirm 的 wiki 页面是"事实"
- Schema 只是"提取规则"，规则的变化不应该改写历史事实
- 如果用户想批量更新旧页面，应该通过显式命令（如 `pw migrate`）来完成，而不是隐式的 schema 副作用

---

## 十一、边界声明

Schema 系统不是万能的。明确它的边界，有助于用户建立合理的期望，也有助于开发者避免过度设计。

### 11.1 Schema 系统能做什么

1. **定义提取规则**：告诉 LLM 从文档中提取什么
2. **定义输出格式**：规定提取结果如何组织成 wiki 页面
3. **定义自定义规则**：添加项目特有的约束和要求
4. **检测规则质量**：基于历史数据评估 schema 的健康度
5. **引导规则优化**：通过 wizard 和信号检测帮助用户改进 schema

### 11.2 Schema 系统不能做什么

1. **不能保证 100% 提取准确率**：LLM 仍然有幻觉和遗漏的可能，preview-confirm 机制是最后的防线
2. **不能自动修复 wiki 页面**：Schema 更新只影响未来的 ingest，不自动修改已有页面
3. **不能替代人类的判断**：Wizard 和 refine 是辅助工具，最终规则仍然需要人类确认
4. **不能处理极度非结构化的输入**：扫描件 OCR 错误严重的文档、纯图片、音频/视频文件不在 Schema 的直接处理范围内
5. **不能跨语言保证一致性**：如果同一个项目混合使用中英文文档，实体链接和一致性检查可能会遇到困难

### 11.3 Schema 系统的适用边界

| 场景 | 适用性 | 说明 |
|---|---|---|
| 会议纪要、决策记录 | 优秀 | decision-log 专门为这类文档设计 |
| 竞品分析、市场调研 | 优秀 | entity-profile 能很好地提取结构化信息 |
| 技术博客、论文 | 优秀 | narrative 适合论证型文档 |
| 用户反馈、访谈 | 良好 | 需要配合 feedback 模板和情绪标注规则 |
| 聊天记录、邮件往来 | 一般 | 可能过于碎片化，default 模板兜底 |
| 扫描件、图片 | 不适用 | 需要先经过 OCR 或其他预处理 |
| 表格密集的金融报告 | 一般 | 需要增强对表格结构的理解能力 |

---

## 十二、总结

### 12.1 核心要点

- PolyWiki 的 Schema 系统采用**三级架构**：内置元模板 → 项目级 schema → 全局共享 schema
- **4 个元模板**（narrative, entity-profile, decision-log, default）覆盖了 90% 以上的文档类型
- **引导式 wizard** 把 schema 定义门槛降到几乎为零
- **自动信号检测**（fallback_rate_high, rule_violation, entity_extraction_low, new_doc_type_detected）持续推动 schema 演化
- **三种更新工作流**（refine / edit / add-template）满足不同技能水平的用户
- **量化健康报告**（`pw schema check`）让 schema 质量可见、可改进
- **版本历史与回滚**确保规则变更安全可控

### 12.2 设计信条

> **Schema 是人类主编权的编码，是知识编译的元规则，是 PolyWiki 从"自动整理"走向"可信编译"的核心支柱。**

### 12.3 下一步阅读

- 想了解资料如何进入系统？→ 参见 [`INGEST-WORKFLOW.redesign.md`](./INGEST-WORKFLOW.redesign.md)
- 想了解质量验证体系？→ 参见 [`QUALITY-VALIDATION.redesign.md`](./QUALITY-VALIDATION.redesign.md)
- 想了解完整系统架构？→ 参见 [`ARCHITECTURE.redesign.md`](./ARCHITECTURE.redesign.md)

---

*设计来源：基于 LLM-wiki 范式、认知负荷理论、prompt 工程最佳实践，以及"人类做主编"的核心信条*
