---
date: 2026-04-15
topic: feedback-shadow-registry
---

# Feedback Shadow Registry

## Problem Frame

PolyWiki 的 `ingest → preview → confirm` 流水线是无状态的。Agent 每次生成 preview 时都从零开始，无法从人类历史修正中学习。结果是：
- 同一类型的分类错误或格式偏差会反复出现
- 人类确认时间不会随使用次数下降
- AGENTS.md 的迭代依赖人类主动回忆和手动总结

Feedback Shadow Registry 的目标是让 PolyWiki 从无状态工具进化为有记忆的协作者，通过静默积累人类修正信号，逐步校准未来的 ingest 策略。

## Requirements

**Data Capture**
- R1. 每次 `polywiki confirm` 执行时，系统必须自动对比该 batch 的 preview 目录与最终被写入 `wiki/` 的文件，记录文件级 diff。
- R2. Diff 数据必须持久化到本地文件系统，不进入 wiki 或 git 历史。
- R3. 数据范围采用「全局共享 + 项目优先」两层模型：通用模式（如标题格式偏好）存入全局 registry；项目特有模式（如特定术语替换）存入项目 registry。

**Pattern Extraction (MVP Layer 1)**
- R4. 在 confirm 完成后，系统必须运行一个轻量的启发式 extractor（无需额外 LLM 调用），从文件级 diff 中识别可复用的简单模式，例如关键词替换、字段重命名、格式偏好。
- R5. 提取出的 patterns 必须带有元数据：首次出现时间、最近出现时间、出现频次、来源项目、置信度（基于频次和一致性）。

**Automatic Consumption**
- R6. 下次 `polywiki ingest` 被调用时，系统必须自动读取全局 patterns 和当前项目的 patterns，将高置信度模式作为 soft hints 注入 LLM prompt。
- R7. Hints 必须以保守方式呈现（如"近期修正中，用户倾向于..."），不得覆盖或削弱 AGENTS.md 中的显式规则。
- R8. 如果某类 pattern 被人类 reject（见 R13），它不得再被注入任何 prompt。

**Human-Readable Report & Control**
- R9. `polywiki feedback report` 必须生成一份结构化的人类可读报告，展示当前活跃 patterns 的列表、来源分布和出现频次。
- R10. `polywiki feedback reject <pattern-id>` 必须允许人类永久屏蔽某个 pattern；`polywiki feedback clear` 必须允许人类清空当前项目的全部 patterns（全局 patterns 不受影响）。
- R11. `polywiki feedback accept <pattern-id>` 可作为可选命令，将某个高置信度 pattern 的文本描述打印到终端，供人类手动复制到 AGENTS.md（MVP 阶段不自动写入 AGENTS.md）。

**Scope Boundaries**
- 不采集未被 confirm 的 preview 数据（只有 confirm 后的 diff 才是有效反馈）。
- MVP 阶段不实现基于 LLM 的周期性深度总结（Layer 2），该功能明确推迟到 v1.1。
- 不自动修改 AGENTS.md 或任何项目规则文件；所有自动校准仅通过 prompt hints 实现。
- 不做段落/句子级别的精细 diff（MVP 为文件级）。

## Success Criteria
- 对同一类型笔记连续修正 3-5 次后，AI 在对应字段上的初稿准确率有可感知的提升。
- 人类能通过 `polywiki feedback report` 在 30 秒内理解当前有哪些活跃 patterns 正在影响 ingest。
- 系统在无网络或 LLM 不可用时，仍能完成 capture 和 consume（pattern extraction 不依赖外部 LLM）。

## Key Decisions
- **保守提示策略**: Patterns 只作为 soft hints 注入 prompt，不生成硬性规则。这避免了自动规则错误固化的问题，同时降低了 MVP 实现复杂度。
- **混合分层架构 (MVP = Layer 1 + Layer 3)**: Layer 1 提供即时反馈循环（零额外 LLM 成本），Layer 3 提供人类监督界面。Layer 2 的 LLM 批量总结因成本和延迟问题推迟。
- **全局 + 项目两层继承**: 个人写作偏好在多项目间共享，项目特定术语不会污染其他项目。

## Dependencies / Assumptions
- 假设 `polywiki confirm` 的实现已经能够可靠地对比 preview 目录和 `wiki/` 目录的最终状态。
- 假设 diff 的存储路径 `~/.polywiki/feedback/` 是设计文档中已批准的纯文件系统存储模型的自然延伸。

## Outstanding Questions

### Resolve Before Planning
- （无阻塞问题）

### Deferred to Planning
- [Needs research] 轻量启发式 extractor 的具体规则集应覆盖哪些模式类型？（例如：标题前缀、章节重命名、链接格式、列表符号偏好）
- [Technical] Hints 应以何种格式注入 LLM prompt（system message appendix 还是 user message prefix）才能被模型稳定注意？
- [Technical] Pattern 存储格式选择 JSON vs JSONL vs YAML？需要权衡查询效率和人类可读性。

## Next Steps

-> `/ce:plan` for structured implementation planning
