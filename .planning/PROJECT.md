# PolyWiki

## 当前状态

- 最新已发布版本：`v1.1 Harness 规则体系`（2026-04-18）
- 上一个发布版本：`v1.0 MVP`（2026-04-15）
- 当前里程碑：`v1.2 初始化与体验补齐`（定义完成，准备从 Phase 9 开始）
- v1.0 里程碑结果：`5` 个阶段、`14` 个计划、`40` 个任务全部完成，正式审计已通过
- 当前产品：本地优先、CLI-first 的知识编译器，已支持 `init`、`ingest`、`manifest`、`diff`、`confirm`、`abort`、`cleanup`
- 当前 Harness 状态：v1.1 已归档，Phase 6–8 全部完成，`scripts/harness/` 六件套、hook 安装器、runtime docs 对齐与 gap closure 验证均已落地
- 发布归档：`.planning/MILESTONES.md`、`.planning/milestones/v1.0-ROADMAP.md`、`.planning/milestones/v1.0-MILESTONE-AUDIT.md`、`.planning/milestones/v1.1-ROADMAP.md`、`.planning/milestones/v1.1-MILESTONE-AUDIT.md`

## 这是什么

PolyWiki 是一款本地优先、编辑器无关的知识编译器，面向生活在终端和 SSH 工作流中的 AI 原生开发者。它将精心筛选的 `raw/` 笔记转换为普通 markdown 文件的批量预览，让人类或 AI CLI 对该预览进行精炼，并且仅在通过显式确认和 Git 支持的安全检查之后，才写入规范的 `wiki/` 目录。

## 核心价值

一个智能体可以将笔记编译成纯 markdown 预览，人类可以在任何内容进入规范 wiki 之前对其进行审查并显式批准。

## 已验证能力

- [x] 使用全局默认值和项目覆盖初始化 PolyWiki 项目。— `v1.0`
- [x] 将支持的原始文件编译为不可变预览批次与结构化清单。— `v1.0`
- [x] 通过 `manifest` / `diff` / `confirm` / `abort` 安全地审阅与应用 wiki 变更。— `v1.0`
- [x] 为主要命令提供稳定的 `--json` 协议、预览清理和终端演示。— `v1.0`
- [x] 为第 1–4 阶段补齐正式验证证据，并使里程碑审计通过。— `v1.0`
- [x] 建立文档统一入口与代理契约，使新代理能通过 `CLAUDE.md` / `AGENTS.md` 理解双仓边界。— `v1.1 Phase 6`
- [x] 建立 `rules/` 规则资产树，覆盖 6 个元规则、7 个职能目录和 `rules/phases/` 阶段映射。— `v1.1 Phase 7`
- [x] 交付 `scripts/harness/` 六件套、clone-local hook 安装器和完整 preflight，并让 docs drift 纳入自动化护栏。— `v1.1 Phase 8`

## 当前里程碑：v1.2 初始化与体验补齐

**状态：** `v1.1 Harness 规则体系` 已完成并归档；`v1.2 初始化与体验补齐` 进入规划执行。

**目标：** 修复 `init → ingest → review → confirm` 首次真实使用中的 P0 缺口，并通过独立实例环境中的完整 E2E 证明新用户可以安全走完整闭环。

**目标功能：**
- 修复 `init` 在已有目录、绝对路径和当前目录匹配场景下的初始化行为。
- 生成可供 AI 代理阅读的 Markdown `AGENTS.md`、最小 `CLAUDE.md`、基础 `.gitignore`，并补齐 Git 初始化/配置引导。
- 让 `confirm` 在未经审阅的 preview 批次上默认拒绝执行，并在确认后给出下一步使用指引。
- 将 `ingest` 收敛为“确定性脚本先处理、外部 AI 只作为可选认知 handoff”的架构，不在 PolyWiki 核心内置模型调用。
- 在 `e2eTest/` 编写真实 E2E case，并在独立实例式目录 `e2eTestDemoEnv/` 中执行完整场景。

**启动输入：**
- `docs/backlog/2026-04-18-init-experience-gaps.md`
- `e2eTest/README.md`
- `e2eTest/e2e-report-2026-04-15-demo-full-flow.md`
- `.planning/milestones/v1.1-ROADMAP.md`
- `.planning/milestones/v1.1-REQUIREMENTS.md`
- `.planning/milestones/v1.1-MILESTONE-AUDIT.md`
- `.planning/RETROSPECTIVE.md`

**Backlog 排序与去重规则：**
- `docs/backlog/2026-04-18-init-experience-gaps.md` 是唯一 canonical backlog；其中已吸收 feedback 与 harness 两条后续 backlog。
- 先做 canonical backlog 中的 `v1.2` workstream：它稳定 `init`、`ingest`、`confirm` 和 E2E 基线，是后续工作的前置条件。
- 后做 canonical backlog 中的 `FEED-01` workstream：只实现 diff capture、registry、监督命令与 vendor-neutral context artifact，不在核心内加入 LLM prompt injection。
- 最后做 canonical backlog 中的 `HARN-01` workstream：用真实 E2E 与 feedback 数据校准 coverage matrix、rule doctest、impact ledger、inventory compiler 等规则增强。

## 后续候选里程碑

- `FEED-01`：Feedback Shadow Registry Foundations（来源：`docs/backlog/2026-04-18-init-experience-gaps.md` 的 FEED-01 workstream）
- `HARN-01`：Harness Calibration & Rule QA（来源：`docs/backlog/2026-04-18-init-experience-gaps.md` 的 HARN-01 workstream）
- `QUERY-01`：为 wiki 增加专用查询命令
- `UNDO-01`：提供围绕安全 Git 恢复的撤销能力
- `DSL-01`：将项目规则从 YAML 演进为可执行 DSL
- `MCP-01`：暴露 MCP 服务端以支持工具集成
- `EDIT-01`：在 CLI 协议稳定后探索编辑器集成
- `DIST-01`：补齐发布自动化与 PyPI 分发

## 不在范围内

- 直接调用 LLM — PolyWiki 保持供应商无关，让外部 AI CLI 生成内容。
- 内置内容获取 — `raw/` 在 v1.0 中由外部工具或手动工作流提供。
- PDF、图像、音频或视频文件的二进制解析 — v1.0 仅解析文本类输入。
- 非 Git 仓库 — Git 是 MVP 的原子性和回滚基础。
- 编辑器特定插件 — VS Code、Obsidian 和其他集成将等到 CLI 循环被验证后再进行。

## 背景

- 目标用户是一人制、AI 原生的构建者，兼顾产品、设计、工程、运营和学习工作。
- v1.0 已验证“原始笔记 → 预览 → 审核 → 确认”的本地优先闭环在终端与 SSH 工作流中可行。
- 当前代码基线约为 `4216` 行 Python（`src/` + `tests`），并在 v1.1 收尾时通过了前序阶段回归门 `46 passed` 与 Harness 定向回归 `20 passed`。
- 规划文档已归档到 `.planning/milestones/`；`v1.1 Harness 规则体系` 已于 2026-04-17 初始化，并于 2026-04-18 完成第 `6`、`7`、`8` 三个阶段及 `08-04` gap closure。
- 阶段执行历史继续保留在 `.planning/phases/`；如需搬迁可后续运行 `/gsd-cleanup`。
- `e2eTest/` 是真实 E2E case 与报告的 canonical 目录；`e2eTestDemoEnv/` 是独立实例式测试仓库，用来模拟真实用户场景，不能与工具仓单测目录混用。

## 约束

- **运行时**：CLI 优先于 Linux/WSL/SSH — 每个主要命令必须支持无头运行并支持 `--json`。
- **存储**：本地优先的文件系统布局 — 预览和 wiki 产物保持为普通文件和目录。
- **安全性**：在写入 `wiki/` 之前，人类确认是强制性的。
- **兼容性**：`AGENTS.md` 是简洁运行时合同，长期规则资产沉淀在 `rules/`；未来 DSL 必须保持与这些文本规则的前向兼容。
- **AI 边界**：PolyWiki 核心保持供应商无关；确定性处理由本地代码完成，AI 只能通过外部 agent 或 vendor-neutral handoff artifact 参与。
- **验证**：真实 E2E case 写在 `e2eTest/`，真实场景执行在 `e2eTestDemoEnv/`，单元测试和 E2E 不能重复承担同一职责。

## 关键决策

| 决策 | 理由 | 结果 |
|----------|-----------|---------|
| 使用标准 markdown 文件的预览目录 | 让人类和 AI CLI 在同一审查产物上协作，而无需锁定特定编辑器 | v1.0 已验证 |
| 在预览文件旁边生成 `manifest.json` | 为智能体提供结构化的变更协议，而无需推断目录状态 | v1.0 已验证 |
| 在写入 `wiki/` 之前需要显式确认 | 保护单人运维人员的规范知识质量 | v1.0 已验证 |
| 使用 Git 提交作为回滚边界 | 避免在 MVP 中发明自定义事务基础设施 | v1.0 已验证 |
| 使用全局默认值加项目覆盖 | 支持多个项目而无需重复维护模板 | v1.0 已验证 |
| 通过共享的信封标准化 `--json` 错误 | 保持无头自动化稳定，而无需扁平化命令特定的成功载荷 | v1.0 已验证 |
| 将显式的孤儿预览清理作为 CLI 命令添加 | 在保留批次共存的同时，为运维人员提供文档化的保留工作流 | v1.0 已验证 |
| 在原始阶段目录内回填验证 | 在不虚构功能归属的情况下关闭里程碑审计缺口 | v1.0 已验证 |
| 将 Harness 规则固化为 `rules/` + `scripts/harness/` | 让安全边界和流程约束成为长期资产，而不是依赖代理临时记忆 | `rules/` 已于 v1.1 Phase 7 验证；`scripts/harness/` 已于 v1.1 Phase 8 + 08-04 gap closure 验证 |
| 继续沿用 Git-backed `wiki/` 安全不变量 | 新的 Harness 体系不能削弱显式确认和可回滚边界 | v1.1 已验证 |
| 先修复首次体验，再做反馈记忆 | Feedback Shadow Registry 依赖稳定的 confirm/diff/ingest 合同；先实现会放大返工风险 | v1.2 决策 |
| 合并两份 feedback backlog | requirements 文档定义 scope，plan 文档提供实现草案；不能作为两个独立功能重复开发 | v1.2 决策 |
| 保持反馈提示 vendor-neutral | 当前产品不内置 LLM；未来 feedback hints 只能作为外部 AI 可读 artifact 或显式 handoff | v1.2 决策 |
| E2E 使用独立实例式目录 | `e2eTestDemoEnv/` 模拟真实 PolyWiki 实例，避免在工具仓内误测真实 `wiki/` 工作流 | v1.2 决策 |

## 演进

本文档在阶段切换和里程碑边界更新。

**每次阶段切换后：**
1. 如有需求被验证，移动到已验证能力并记录阶段来源。
2. 如有范围收缩或扩张，更新当前里程碑目标和后续候选里程碑。
3. 如有新的关键决策，补充到关键决策表。

**每次里程碑完成后：**
1. 复核“这是什么”和“核心价值”是否仍准确。
2. 更新当前状态、背景和约束，使其反映最新交付。
3. 审核后续候选里程碑，决定哪些进入下一轮范围定义。

---
*最后更新：2026-04-18，v1.2 里程碑定义后*
