# 需求：PolyWiki v1.2 初始化与体验补齐

**定义日期：** 2026-04-18
**核心价值：** 一个智能体可以将笔记编译成纯 markdown 预览，人类可以在任何内容进入规范 wiki 之前对其进行审查并显式批准。
**里程碑目标：** 修复 `init → ingest → review → confirm` 首次真实使用中的 P0 缺口，并通过独立实例环境中的完整 E2E 证明新用户可以安全走完整闭环。

## v1.2 需求

### 初始化与脚手架

- [ ] **INIT-01**：用户可以对已存在的绝对路径目录运行 `polywiki init <path>`，并在该目录原地完成初始化或获得清晰修复提示。
- [ ] **INIT-02**：用户在目标目录内部运行 `polywiki init <当前目录名>` 时，不会意外创建同名嵌套目录。
- [ ] **INIT-03**：`polywiki init` 生成的 `AGENTS.md` 是面向 AI 代理的 Markdown 指令文档，而不是 YAML 配置 dump。
- [ ] **INIT-04**：`polywiki init` 同时生成最小 `CLAUDE.md`，说明目录结构、常用命令、工作流和领域上下文。
- [ ] **INIT-05**：`polywiki init` 自动处理 Git 初始化和基础 `.gitignore`；当 Git 或用户身份配置缺失时，输出可操作的修复引导。

### 审阅与确认

- [ ] **CONF-01**：未经 `diff`、`manifest` 或等价审阅动作标记的 preview 批次，`polywiki confirm <batch-id>` 默认拒绝执行。
- [ ] **CONF-02**：脚本/CI 场景可以通过显式 override 路径确认已理解风险，但默认用户路径必须先审阅 preview。
- [ ] **CONF-03**：成功 `confirm` 后，终端输出包含查看 `wiki/index.md`、搜索 wiki、继续添加 raw 素材等下一步引导。

### 确定性 Ingest

- [ ] **ING-01**：`polywiki ingest` 在任何可选 AI handoff 前，用本地确定性代码完成文件发现、类型检测、frontmatter 提取、required section 检查和链接规范化。
- [ ] **ING-02**：preview / manifest 的结构由项目配置和模板确定性生成，不依赖模型生成 schema。
- [ ] **ING-03**：`polywiki ingest` 输出处理统计，区分脚本层操作、可选外部 AI handoff 建议和总耗时；PolyWiki 核心不内置供应商特定 LLM 调用。

### 真实 E2E

- [ ] **E2E-01**：真实 E2E case 和报告维护在 `e2eTest/`，并明确步骤、期望输出和失败诊断。
- [ ] **E2E-02**：完整 E2E 执行在独立实例式目录 `e2eTestDemoEnv/` 中完成，而不是复用工具仓临时目录。
- [ ] **E2E-03**：E2E 覆盖 `init → ingest → manifest/diff → confirm → abort/cleanup`，并包含新 review gate、Git bootstrap、Markdown agent docs 和 deterministic ingest 统计。

## 后续需求

### Feedback Shadow Registry

- **FEED-01**：`confirm` 可以捕获 preview 与最终 wiki 内容的文件级 diff，并写入本地 registry。
- **FEED-02**：系统可以用轻量启发式 extractor 维护 patterns，并提供 `feedback report/reject/clear/accept` 等人类监督命令。
- **FEED-03**：系统可以生成 vendor-neutral feedback hint artifact 供外部 AI agent 读取，但不在 PolyWiki 核心中内置 LLM prompt 注入。

### Harness Calibration

- **HARN-01**：维护者可以用 coverage matrix 对比 Harness 设计承诺与仓库现实。
- **HARN-02**：关键规则拥有 doctest-like scenario fixtures，验证未知仓库停止、`wiki/` 写入确认等典型语义。
- **HARN-03**：影响分级、waiver/arbitration 和规则索引拥有轻量校准/编译机制，且不演化为语义规则引擎。

## 不在范围内

| 功能 | 原因 |
|---------|--------|
| Feedback Shadow Registry 完整实现 | 依赖 v1.2 稳定后的 `confirm`、`diff`、`ingest` 合同；两份 feedback backlog 合并为后续同一功能 |
| 内置 LLM 调用或直接 prompt 注入 | 与 PolyWiki 供应商无关、CLI-first 的当前产品边界冲突 |
| PEP 660 / PyPI / PATH 分发工作 | 属于安装分发里程碑，不能挤占 P0 首次体验与 E2E 修复 |
| Harness coverage matrix / rule doctest / impact ledger | 需要 v1.2 真实 E2E 和后续 feedback 使用数据作为校准输入 |
| 查询、撤销、MCP、编辑器集成 | 不解决当前 `init → ingest → confirm` 首次上手缺口 |

## Backlog 排序

| 顺序 | Canonical backlog | Workstream | 本轮处理方式 |
|------|-------------------|------------|----------------|
| 1 | `docs/backlog/2026-04-18-init-experience-gaps.md` | `v1.2` | 当前 milestone 主范围 |
| 2 | `docs/backlog/2026-04-18-init-experience-gaps.md` | `FEED-01` | 后续功能；不在核心中做 prompt injection |
| 3 | `docs/backlog/2026-04-18-init-experience-gaps.md` | `HARN-01` | 后续质量里程碑；等待真实验证数据 |

## 可追溯性

| 需求 | 阶段 | 状态 |
|-------------|-------|--------|
| INIT-01 | 第 9 阶段 | Pending |
| INIT-02 | 第 9 阶段 | Pending |
| INIT-03 | 第 9 阶段 | Pending |
| INIT-04 | 第 9 阶段 | Pending |
| INIT-05 | 第 9 阶段 | Pending |
| CONF-01 | 第 10 阶段 | Pending |
| CONF-02 | 第 10 阶段 | Pending |
| CONF-03 | 第 10 阶段 | Pending |
| ING-01 | 第 11 阶段 | Pending |
| ING-02 | 第 11 阶段 | Pending |
| ING-03 | 第 11 阶段 | Pending |
| E2E-01 | 第 12 阶段 | Pending |
| E2E-02 | 第 12 阶段 | Pending |
| E2E-03 | 第 12 阶段 | Pending |

**覆盖度：**
- v1.2 需求：共 14 项
- 已映射到阶段：14
- 未映射：0 ✓

---
*需求定义日期：2026-04-18*
*最后更新：2026-04-18，v1.2 里程碑定义后*
