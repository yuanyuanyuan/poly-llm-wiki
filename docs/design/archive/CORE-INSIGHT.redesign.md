# PolyWiki Redesign 核心洞察

> 本文档是 [`README.redesign.md`](./README.redesign.md) 和 [`ARCHITECTURE.redesign.md`](./ARCHITECTURE.redesign.md) 的补充，专门解释 PolyWiki redesign 的动机与核心信条修正。
>
> 目标：让读者理解"为什么需要 redesign"以及"redesign 修正了什么结构性问题"。

---

## 原版设计的结构性错位

原版 PolyWiki 将 `pw lint`（矛盾检测）和 L0-L3 层级索引放在 **Phase 2/3**，MVP 阶段仅提供 `ingest` + `query` 两个基础命令。

这造成了一个根本性的产品定位错位：

- **MVP 贩卖的是"自动整理笔记"**
- 但"自动整理"是一个红海功能——Notion AI、Obsidian 插件、甚至各类 LLM 工具都能做
- 更致命的是，LLM 直接写入 `wiki/`，人类只能"事后浏览"
- 这与"人类做主编"的产品信条形成了**制度性矛盾**

用户在 MVP 阶段的真实体验是：

1. "AI 总结的内容不知道对不对"
2. "它创建了一些我不想要的页面"
3. "有个链接明显是错误的"
4. 反复几次后放弃，根本不会等到 Phase 2 的 lint 功能上线

这种错位的本质在于：**MVP 没有解决信任问题，反而在消耗信任。**

---

## Redesign 的核心修正

Redesign 将"可验证"从完整版的附加功能，变成了 **MVP 的默认机制**。

核心信条修正为：

> **人类做主编 = 人类拥有最终编辑权。LLM 只写草稿，人类一键定稿。**

这不是简单的 UX 优化，而是整个产品范式的转变：

| 原版范式 | Redesign 范式 |
|---|---|
| AI 自动整理 | AI 辅助编译 |
| 人类事后浏览 | 人类事前确认 |
| 信任建立在长期使用后 | 信任在每次交互中积累 |
| 质量靠 lint 兜底 | 质量从 preview 开始可控 |

具体表现为四个机制设计：

1. **`pw ingest` 不直接写 wiki** —— 先生成 `preview/diff`，TUI 确认后才 apply
2. **`pw inspect` 让质量可量化、可修复** —— 每个页面都有明确的评分和修复建议
3. **`pw triage` + `pw classify` 解决决策瘫痪** —— 用户不再困惑"我该 ingest 什么"
4. **引导式 wizard 生成 schema** —— 将规则定义门槛降到几乎为零

---

## 用户弃用心理曲线

原版设计的问题可以通过一条心理曲线来理解：

```text
信任度
  │
  │      ╭────╮
  │     ╱      ╲        ← 原版：第一次 ingest 后信任骤降
  │    ╱        ╲─────────→ 弃用（等不到 Phase 2）
  │   ╱
  │  ╱    ╭──────────────╮
  │ ╱    ╱                ╲────→ Redesign：preview 机制缓冲了信任下跌
  │╱    ╱
  └────╱────────────────────────→ 使用次数
       1   2   3   4   5   6

       ↑
    原版：此处直接写入 wiki，错误无法拦截
    Redesign：此处出现 preview，人类拥有否决权
```

这条曲线的关键洞察是：**用户的第一次 bad experience 的杀伤力，远大于第十次 good experience 的修复力。**

Redesign 的 preview-confirm 机制本质上是在"第一次"和"每一次"之间插入了一个缓冲带，让用户的不良体验被拦截在写入之前，而不是在写入之后被迫接受。

---

## 设计原理

### 为什么"人类做主编"必须是制度而非口号？

原版设计在文档中写道"人类做主编"，但系统机制是"LLM 直接写 wiki"。这是一个典型的**口号与机制脱节**。

Redesign 的设计原则是：**信条必须被编码进默认工作流。**

- 如果 ingest 的默认路径是"直接写入"，那么"人类做主编"就是一句空话
- 如果 ingest 的默认路径是"preview → confirm → apply"，那么"人类做主编"就是系统强制执行的制度

### 为什么可验证性比自动化更重要？

在 LLM 时代，自动化已经泛滥。用户不缺"自动整理"的工具，缺的是"敢用"的工具。

可验证性解决的是**心理契约**问题：

- 用户愿意付出的认知成本，与他们对结果可控性的感知成正比
- Preview 让用户感到"我在把关"，这种参与感反而降低了使用门槛
- 一键定稿的仪式感强化了"这是我的知识库"的所有权认知

### 为什么 schema 门槛必须降到零？

原版要求用户自己写 schema，这假设了用户：

1. 清楚自己想要什么
2. 有能力将需求转化为结构化规则
3. 愿意在还没看到价值之前就投入配置成本

这三个假设对大多数用户都不成立。Redesign 的 wizard 通过选择题和示例引导，把 schema 创建变成了一个**发现过程**——用户在使用中逐渐明确自己的需求，而不是在开始前就被配置吓退。

---

## 边界声明

本文档**不涵盖**以下内容：

- 具体的 MVP/完整版功能清单 → 参见 [`ARCHITECTURE.redesign.md`](./ARCHITECTURE.redesign.md)
- Schema 系统的技术细节和 YAML 规范 → 参见 [`SCHEMA-SYSTEM.redesign.md`](./SCHEMA-SYSTEM.redesign.md)
- Ingest 七步工作流的完整流程图 → 参见 [`INGEST-WORKFLOW.redesign.md`](./INGEST-WORKFLOW.redesign.md)
- 质量验证四层体系的实现细节 → 参见 [`QUALITY-VALIDATION.redesign.md`](./QUALITY-VALIDATION.redesign.md)

---

## 总结

- 原版 PolyWiki 的致命问题是 MVP 贩卖"自动整理"，但 LLM 直接写 wiki 与"人类做主编"形成制度性矛盾
- Redesign 的核心修正：将"可验证"变成 MVP 默认机制，LLM 只写草稿，人类一键定稿
- Preview-confirm 机制拦截了用户的第一次 bad experience，这是降低早期弃用率的关键
- "人类做主编"必须是系统默认工作流，而不是文档口号
- 在 LLM 泛滥的时代，可验证性比自动化更能建立用户信任和长期粘性
