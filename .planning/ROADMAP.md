# PolyWiki Roadmap

## Milestones

- ◆ **v1.2 初始化与体验补齐** — Phases 9-12（active 2026-04-18）
- ✅ **v1.1 Harness 规则体系** — Phases 6-8（shipped 2026-04-18）— see `.planning/milestones/v1.1-ROADMAP.md`
- ✅ **v1.0 MVP** — Phases 1-5（shipped 2026-04-15）— see `.planning/milestones/v1.0-ROADMAP.md`

## Current State

- 当前活跃 milestone：`v1.2 初始化与体验补齐`。
- 下一步从 Phase 9 开始，先修复 `init` 脚手架与仓库引导。
- 当前项目状态见 `.planning/STATE.md`，历史发布摘要见 `.planning/MILESTONES.md`。

## Milestone v1.2 Overview

PolyWiki v1.2 聚焦首次真实使用体验：先让 `init` 在真实目录中可靠初始化并生成正确的代理文档，再让 `confirm` 强制经过 preview 审阅，随后把 `ingest` 的确定性环节从可选 AI handoff 中拆开，最后用 `e2eTest/` + `e2eTestDemoEnv/` 完成真实场景验证。

## Phases

- [ ] **Phase 9: 初始化脚手架与仓库引导** — 修复已有目录/路径初始化行为，生成 Markdown `AGENTS.md`、`CLAUDE.md`、`.gitignore`，并补齐 Git bootstrap。
- [ ] **Phase 10: 审阅门禁与确认体验** — 为 `confirm` 增加 preview reviewed gate、显式 override 路径和成功后的下一步指引。
- [ ] **Phase 11: 确定性 Ingest 管线** — 将文件发现、schema/manifest 结构、frontmatter/section/link 检查和统计输出收敛到本地确定性代码。
- [ ] **Phase 12: 真实场景 E2E 与回归证据** — 在 `e2eTest/` 编写真实 case，并在 `e2eTestDemoEnv/` 执行完整 first-run 工作流。

## Phase Details

### Phase 9: 初始化脚手架与仓库引导
**Goal:** 新用户可以在已有目录或目标目录内安全运行 `polywiki init`，并立即获得 Git-backed、AI-readable 的实例仓脚手架。
**Depends on:** v1.1 归档完成
**Requirements:** INIT-01、INIT-02、INIT-03、INIT-04、INIT-05
**Canonical refs:** `docs/backlog/2026-04-18-init-experience-gaps.md`、`src/polywiki/commands/init.py`、`src/polywiki/scaffold.py`、`src/polywiki/config/agents_rules.py`
**Success Criteria:**
  1. `polywiki init /existing/path` 和在目标目录内运行 `polywiki init <dirname>` 不会抛出误导性路径错误或创建嵌套项目。
  2. 新实例包含 Markdown `AGENTS.md`、最小 `CLAUDE.md`、基础 `.gitignore` 和 Git 初始化/配置引导。
  3. 现有自定义文件不会被静默覆盖。

### Phase 10: 审阅门禁与确认体验
**Goal:** `confirm` 只能应用已审阅的 preview 批次，并在成功后引导用户继续检查和使用 wiki。
**Depends on:** Phase 9
**Requirements:** CONF-01、CONF-02、CONF-03
**Canonical refs:** `docs/backlog/2026-04-18-init-experience-gaps.md`、`src/polywiki/commands/confirm.py`、`src/polywiki/apply/service.py`、`src/polywiki/commands/diff.py`、`src/polywiki/commands/manifest.py`
**Success Criteria:**
  1. 未经 `diff`、`manifest` 或等价审阅标记的 batch 默认无法 `confirm`。
  2. 自动化场景只有通过显式 override 才能跳过 review gate，并且 JSON 错误合同稳定。
  3. 成功确认后的文本输出包含查看索引、搜索 wiki、继续添加 raw 的下一步提示。

### Phase 11: 确定性 Ingest 管线
**Goal:** `ingest` 的确定性工作由本地脚本层完成，任何 AI 参与都保持外部、可选、供应商无关。
**Depends on:** Phase 9
**Requirements:** ING-01、ING-02、ING-03
**Canonical refs:** `docs/backlog/2026-04-18-init-experience-gaps.md`、`src/polywiki/commands/ingest.py`、`src/polywiki/ingest/`、`src/polywiki/templates/`
**Success Criteria:**
  1. 文件发现、类型检测、frontmatter、required sections、wikilink/markdown link 规范化都有本地确定性路径。
  2. preview / manifest 结构由 config 和 template 推导，不依赖模型生成 schema。
  3. `ingest` 输出能区分脚本层操作与可选外部 AI handoff，且不引入内置 LLM 供应商依赖。

### Phase 12: 真实场景 E2E 与回归证据
**Goal:** 用独立实例式目录证明 v1.2 首次使用闭环可真实执行，并把 case 固化为后续回归资产。
**Depends on:** Phase 9、Phase 10、Phase 11
**Requirements:** E2E-01、E2E-02、E2E-03
**Canonical refs:** `e2eTest/README.md`、`e2eTest/e2e-report-2026-04-15-demo-full-flow.md`、`e2eTestDemoEnv/`
**Success Criteria:**
  1. `e2eTest/` 中存在可复现的 v1.2 first-run E2E case 和报告模板。
  2. E2E 在 `e2eTestDemoEnv/` 中执行，覆盖 `init → ingest → manifest/diff → confirm → abort/cleanup`。
  3. E2E 明确验证 review gate、Git bootstrap、Markdown agent docs、deterministic ingest stats 和 wiki 安全边界。

## Deferred Directions

- `FEED-01`：Feedback Shadow Registry Foundations — 来源于 canonical backlog 的 FEED-01 workstream，排在 v1.2 之后；先做 capture/store/report/control，再做 vendor-neutral context artifact。
- `HARN-01`：Harness Calibration & Rule QA — 来源于 canonical backlog 的 HARN-01 workstream，排在 v1.2/v1.3 之后，用真实 E2E 和 feedback 数据校准 coverage matrix、rule doctest、impact ledger 与 inventory compiler。
- `QUERY-01`：为 wiki 增加专用查询命令
- `UNDO-01`：提供围绕安全 Git 恢复的撤销能力
- `DSL-01`：将项目规则从 YAML 演进为可执行 DSL
- `MCP-01`：暴露 MCP 服务端以支持工具集成
- `EDIT-01`：在 CLI 协议稳定后探索编辑器集成
- `DIST-01`：补齐发布自动化与 PyPI 分发
