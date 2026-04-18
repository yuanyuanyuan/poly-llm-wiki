# Backlog: v1.2 首次体验与后续能力对齐

> **Canonical backlog**
>
> 本文件吸收并取代以下历史 backlog 的实施含义：
> - 本文件在 2026-04-18 之前的初始化缺口版本
> - `docs/backlog/2026-04-15-feedback-shadow-registry-requirements.md`
> - `docs/backlog/2026-04-15-001-feat-feedback-shadow-registry-plan.md`
> - `docs/backlog/2026-04-17-polywiki-harness-rules-ideation.md`
>
> 日期：2026-04-18  
> 来源：`stark-llm-wiki` 初始化 dogfooding + v1.1 Harness 收尾后的 backlog 合并整理

---

## 1. 合并结论

这些 backlog 并不是应该并行落地的独立工作流，而是 3 条前后依赖明确的工作流：

1. **v1.2 首次体验补齐**  
   先修复 `init → ingest → review → confirm` 的首次真实使用缺口，并补齐真实 E2E。
2. **FEED-01 Feedback Shadow Registry**  
   在 v1.2 稳定后的 `confirm` / `ingest` 合同之上，增加 human correction memory。
3. **HARN-01 Harness Calibration & Rule QA**  
   在 v1.2 与 FEED-01 产生真实证据后，再做规则校准、覆盖矩阵和 scenario fixtures。

**排序结论：**

- `v1.2` 先做
- `FEED-01` 后做
- `HARN-01` 最后做

---

## 2. 去重与冲突消解

### 2.1 `v1.2` 拥有的范围

以下事项只在 `v1.2` 中实现，不在其他 backlog 中重复：

- `init` 已有目录 / 绝对路径 / 当前目录同名初始化行为
- Markdown `AGENTS.md`、最小 `CLAUDE.md`、基础 `.gitignore`
- Git bootstrap 与 `git config` 引导
- `confirm` 的 preview review gate
- `confirm` 成功后的下一步引导
- deterministic ingest（文件发现、frontmatter、required sections、链接规范化、统计输出）
- `e2eTest/` + `e2eTestDemoEnv/` 的真实 E2E 基线

### 2.2 `FEED-01` 不再做的事情

为避免和 `v1.2` 冲突，Feedback Shadow Registry 不再：

- 重新定义 `confirm` 的 review gate
- 重新设计 deterministic ingest 主流程
- 在 PolyWiki 核心中直接注入 LLM prompt
- 在 PolyWiki 核心中引入供应商特定模型调用
- 自动改写 `AGENTS.md`、`CLAUDE.md` 或规则文件

`FEED-01` 的职责改为：

- 从**已成功 confirm** 的真实人工修正中捕获 diff
- 维护 feedback registry
- 生成 **vendor-neutral feedback context artifact**
- 提供 `feedback report/reject/clear/accept/context` 这类监督入口

### 2.3 `HARN-01` 不再做的事情

为避免和 `v1.2` 冲突，Harness backlog 不再优先实现：

- 与 v1.2 重复的 workspace identity runtime guard
- 与 `e2eTest/` 重复的产品级 E2E case
- 任何语义规则引擎式的自动裁决系统

`HARN-01` 的职责改为：

- 校准 `rules/` 与仓库现实的漂移
- 为关键规则增加 scenario fixtures
- 用真实数据校准 impact / waiver / inventory 机制

### 2.4 测试边界

- `tests/`：单元/集成/合同测试
- `e2eTest/`：真实 E2E case 与报告
- `e2eTestDemoEnv/`：独立实例式执行环境

三者职责不同，不合并，不重复承担同一层验证。

---

## 3. Workstream A — v1.2 首次体验补齐

### 3.1 目标

让新用户可以在真实目录中可靠地执行：

`init → ingest → manifest/diff → confirm → abort/cleanup`

并在全过程中保持：

- `wiki/` 显式确认不变量
- Git-backed 恢复边界
- CLI-first / local-first / vendor-neutral 边界

### 3.2 范围

#### A1. 初始化脚手架

1. **已有目录绝对路径初始化**
   - `polywiki init /existing/path` 可以原地初始化，或给出清晰修复提示
2. **当前目录同名嵌套问题**
   - 在目标目录内部运行 `polywiki init <dirname>` 不再创建嵌套目录
3. **Markdown `AGENTS.md`**
   - 生成面向 AI 代理的运行时指令文档，而不是 YAML dump
4. **最小 `CLAUDE.md`**
   - 生成目录结构、工作流、常用命令与边界说明
5. **Git bootstrap**
   - 自动初始化 Git，或给出安装 / `user.name` / `user.email` 引导
6. **基础 `.gitignore`**
   - 默认忽略 `.polywiki/`、OS 文件、编辑器临时文件
   - 不忽略 `raw/`

#### A2. 审阅与确认体验

7. **Preview review gate**
   - 未经过 `diff`、`manifest` 或等价审阅动作的 batch 默认不可 `confirm`
8. **Confirm 后使用引导**
   - 成功后输出查看索引、搜索 wiki、继续添加 raw 的下一步提示

#### A3. Deterministic ingest

9. **确定性处理先行**
   - 文件发现
   - 文件类型检测
   - frontmatter 提取
   - required sections 检查
   - wikilink / markdown link 规范化
   - preview / manifest 结构生成
10. **供应商无关的 AI 边界**
   - PolyWiki 核心不直接调用 LLM
   - 若用户使用外部 AI，只通过显式 handoff 或 artifact 参与
11. **统计输出**
   - 输出文件数、确定性步骤数、外部 AI handoff 次数/状态、总耗时

示例：

```text
ingest 完成统计:
- 文件处理: 15
- 确定性步骤: 45
- 外部 AI handoff: 0
- 总耗时: 2.3s
```

#### A4. 真实 E2E

12. **Canonical E2E case**
   - 在 `e2eTest/` 编写真实 first-run case
13. **独立实例式执行环境**
   - 在 `e2eTestDemoEnv/` 执行，不复用工具仓临时目录
14. **覆盖闭环**
   - 覆盖 `init → ingest → manifest/diff → confirm → abort/cleanup`
   - 显式验证 review gate、Git bootstrap、Markdown agent docs、deterministic ingest 统计

### 3.3 暂不纳入 v1.2

- `pip install -e .` / PEP 660
- PyPI 分发
- PATH/installer 体验

这些属于独立的分发里程碑，不应与当前 P0 首次体验修复混在一起。

---

## 4. Workstream B — FEED-01 Feedback Shadow Registry

### 4.1 目标

让 PolyWiki 能从**已 confirm 的人工修正**中积累记忆，但仍保持：

- local-first
- vendor-neutral
- human-reviewed
- 不自动改写规则

### 4.2 依赖

开始前必须已有：

- v1.2 的 review gate
- v1.2 的 deterministic ingest 合同
- v1.2 的 canonical E2E 基线

### 4.3 范围

1. **Diff capture**
   - 在成功 `confirm` 后记录 preview 与最终 wiki 的文件级 diff
2. **Pattern store**
   - 提供 project + global 两层 registry
3. **Heuristic extractor**
   - 用零额外 LLM 调用提取标题、章节名、列表格式、关键词替换等模式
4. **Human supervision**
   - `feedback report`
   - `feedback reject <id>`
   - `feedback clear`
   - `feedback accept <id>`
5. **Vendor-neutral context artifact**
   - 生成 Markdown / JSON 的 feedback context，供用户或外部 agent 在下次 ingest 前读取

### 4.4 明确不做

- 不在 PolyWiki 核心中直接做 prompt injection
- 不在 PolyWiki 核心中绑定任何 LLM provider
- 不自动更新 `AGENTS.md`
- 不把 feedback 系统做成新的规则引擎
- 不采集未 confirm 的 preview

### 4.5 推荐实现顺序

1. Diff capture
2. Pattern store
3. Heuristic extractor
4. CLI supervision commands
5. Context artifact rendering

---

## 5. Workstream C — HARN-01 Harness Calibration & Rule QA

### 5.1 目标

让 Harness 从“已存在规则和脚本”演进为“可校准、可验证、可持续维护”的规则质量体系。

### 5.2 依赖

开始前最好已有：

- v1.2 的真实 E2E 证据
- FEED-01 或至少若干真实例外/override/impact 样本

### 5.3 优先想法

1. **Harness Coverage Matrix**
   - 对齐设计承诺、`rules/` 现实、脚本和文档引用
2. **Rule Doctest / Scenario Fixtures**
   - 为未知仓库停止、`wiki/` 写入确认、工具链中立等元规则补场景样例
3. **Impact Calibration Ledger**
   - 收集 Large/Critical 触发数据，校准当前阈值
4. **Rule Inventory Compiler**
   - 自动生成 checklist / index / drift 告警
5. **Waiver & Arbitration Ledger**
   - 把 override、skip、裁决记录沉淀为后续规则输入
6. **Sensitivity Ladder**
   - 在真实实例数据路径更稳定后，再增强敏感度分级

### 5.4 明确不做

- 与 v1.2 重复的 workspace identity runtime guards
- 把 `tests/` 与 `e2eTest/` 合并
- 完整语义规则引擎
- 自动确认低风险 `wiki/` 变更

---

## 6. 推荐实施顺序

### Milestone 1 — `v1.2 初始化与体验补齐`

- Phase 9：初始化脚手架与仓库引导
- Phase 10：审阅门禁与确认体验
- Phase 11：确定性 ingest 管线
- Phase 12：真实场景 E2E 与回归证据

### Milestone 2 — `FEED-01 Feedback Shadow Registry Foundations`

- Diff capture
- Pattern store
- Extractor
- CLI supervision
- Context artifact

### Milestone 3 — `HARN-01 Harness Calibration & Rule QA`

- Coverage matrix
- Rule doctest
- Impact calibration
- Inventory / waiver / sensitivity follow-up

---

## 7. 历史文档吸收映射

| 历史文档 | 当前用途 | 吸收位置 |
|---------|---------|---------|
| `2026-04-18-init-experience-gaps.md` | `v1.2` 主范围 | 第 3 节 |
| `2026-04-15-feedback-shadow-registry-requirements.md` | `FEED-01` 需求来源 | 第 4 节 |
| `2026-04-15-001-feat-feedback-shadow-registry-plan.md` | `FEED-01` 实现草案来源 | 第 4 节 |
| `2026-04-17-polywiki-harness-rules-ideation.md` | `HARN-01` 想法来源 | 第 5 节 |

旧文档保留为 **deprecated redirect**，避免悬空链接，但此文件是唯一 canonical backlog。
