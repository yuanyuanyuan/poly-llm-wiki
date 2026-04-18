---
date: 2026-04-17
topic: polywiki-harness-rules
focus:
  - poly-llm-wiki/docs/superpowers/specs/2026-04-17-harness-rules-design-merged.md
  - poly-llm-wiki/docs/RULES-BLINDSPOTS-and-rationale.md
---

# Ideation: PolyWiki Harness Rules Improvements

## Codebase Context

**Codebase context**

- `poly-llm-wiki` 是一个 Python `3.12+` 的 Typer CLI，依赖 `pydantic`、`rich`，测试框架为 `pytest`；项目已经发布 `v1.0 MVP`，当前主价值仍是 CLI-first、local-first、Git-backed 的知识编译工作流。
- 这次 ideation 聚焦的两份文档把 Harness 规则系统设计得很完整：6 个 meta 文件、按职能拆分的 `rules/*`、`scripts/harness/` 套件、阶段规则、ops/docs/lint/review 子目录、以及一整套 blindspots/ADR/rationale。
- 但仓库现实和设计之间有明显缝隙：当前已经存在 `rules/README.md`、`rules/CHECKLIST.md`、`rules/meta/00-rule-of-rules.md`、`rules/meta/01-impact-assessment.md`，却还没有设计文档所设想的完整 `scripts/harness/` 套件；`rules/00-meta`、`rules/10-dev`、`rules/20-test`、`rules/30-doc`、`rules/40-release` 也与较新的 `rules/meta`、`rules/dev`、`rules/test`、`rules/commit` 并存，说明迁移与索引一致性已经是现实问题。
- `.planning/PROJECT.md` 显示 v1.0 已完成并归档，下一里程碑尚未重新定义，因此当前最值得探索的不是再扩功能，而是把 Harness 从“设计正确”推进到“可观察、可校准、可验证、可演进”。

**Past learnings**

- 未发现 `docs/solutions/` 或等价的 institutional learnings 目录。
- 仅发现一份 2026-04-15 的 PolyWiki 整体产品 ideation 文档；它偏产品/agent-native 能力，不直接覆盖这次的 harness 规则子主题，因此本次单独开新文档。

## Ranked Ideas

### 1. Harness Coverage Matrix
**Description:** 增加一个“设计承诺 → 仓库现实”的覆盖矩阵，自动映射合并设计文档里声明的规则文件、脚本、AGENTS/CLAUDE 引用、阶段映射是否已存在、缺失、重名、漂移或已过时。产物可以是 `scripts/harness/check-coverage.py` + `docs/harness/status.md`，也可以先从纯静态报告开始。
**Rationale:** 当前最明显的痛点不是“缺想法”，而是“设计和仓库正在分叉”：旧骨架和新骨架并存、`scripts/harness/` 尚未落地、blindspots 中若干条款只存在于文档。Coverage matrix 会成为 rollout 的控制面板，避免规则文档悄悄失真。
**Downsides:** 需要维护“设计承诺清单”或轻量元数据；如果不自动更新，可能又变成新的漂移源。
**Confidence:** 93%
**Complexity:** Medium
**Status:** Unexplored

### 2. Impact Calibration Ledger
**Description:** 为 `check-impact.py` / review 流程增加轻量观测：记录每次触发了哪些 Large/Critical 条件、最终采用了什么严谨度、后续人工/AI 是否认为这是误报或漏报，并按周或按月生成校准报告。
**Rationale:** 两份文档都明确承认影响阈值只是 “v1 假设”。如果没有真实触发数据，>3 文件、>10 行删除、核心模块列表就永远只是经验猜测，既可能制造过度审查，也可能制造虚假的安全感。
**Downsides:** 要设计最小可用的标签体系；如果记录过程太重，会让日常开发产生额外摩擦。
**Confidence:** 90%
**Complexity:** Medium
**Status:** Unexplored

### 3. Rule Doctest / Scenario Fixtures
**Description:** 为关键元规则建立一组可执行的场景样例，例如“未知仓库必须停下确认”“没有显式确认时禁止写 `wiki/`”“工具链中立要求描述结果而不是步骤”。`check-rules.py` 只校验这些样例是否仍能被当前规则文本支持，而不升级成完整语义引擎。
**Rationale:** blindspot #8 是当前最清晰、最具体、也最未解决的缺口。场景样例能用很小的工程代价，把“规则本身没有测试”从纯文档约定推进到确定性验证。
**Downsides:** 只能覆盖典型场景，无法证明全部语义；如果例子设计得太窄，容易让规则朝样例过拟合。
**Confidence:** 89%
**Complexity:** Medium
**Status:** Unexplored

### 4. Workspace Identity Handshake
**Description:** 在任何高风险文件操作前，先通过一个极轻量 preflight 判断当前目录属于“工具仓库 / wiki 实例 / 未知目录”哪一类，并输出相应护栏；当结果是未知目录时，要求显式确认后才继续。
**Rationale:** 文档自己承认 blindspot #3 只“部分解决”，目前仍然高度依赖 agent 自我声明。路径识别错误是少见但代价极高的事故类型，最适合用确定性 preflight 封住。
**Downsides:** 会给脚本化流程增加一点摩擦；需要为明确可信的自动化场景设计绕过机制。
**Confidence:** 87%
**Complexity:** Low-Medium
**Status:** Unexplored

### 5. Sensitivity Ladder for Instance Data
**Description:** 正式采纳 blindspot #7 中提到的 Level 1/2/3 数据敏感度分级，并把它连接到外部动作检查：例如读取 `raw/` 是正常场景，但当路径落在更敏感目录时，任何第三方上传、外部 API 调试、paste/gist 类动作都需要双重确认或直接禁止。
**Rationale:** 现在的设计更偏“防误提交”，但对“防外传”还偏粗。随着真实 wiki 实例出现，这会从理论问题变成实际风险；而且它很好地强化了 PolyWiki 的 local-first 叙事。
**Downsides:** 路径和敏感度的映射不一定天然稳定；前期容易出现误报，需要约定清晰目录规范。
**Confidence:** 84%
**Complexity:** Medium
**Status:** Unexplored

### 6. Rule Inventory Compiler
**Description:** 为规则文件增加最小元数据或集中 registry，然后自动生成 `rules/CHECKLIST.md`、`rules/README.md`、phase 映射索引和重复/失配告警；同时显式标记 legacy 目录与新目录的关系。
**Rationale:** Open Question 已经点名“规则数量膨胀后的索引机制”，而仓库现实里也已经出现旧规则树和新规则树并存。把索引从手工维护升级为编译产物，是限制规则熵增的直接手段。
**Downsides:** 一不小心就会滑向“规则引擎”；必须严格把元数据控制在导航/索引层，而不是解释逻辑层。
**Confidence:** 82%
**Complexity:** Medium
**Status:** Unexplored

### 7. Waiver & Arbitration Ledger
**Description:** 把用户 override、`--skip`、AI 间规则冲突裁决，统一记成一份轻量 waiver/arbitration ledger，记录原因、风险级别、是否需要回写规则、是否应进入 backlog。
**Rationale:** 设计文档定义了“冲突时用户裁决”和部分 `--skip` 机制，但还没有把这些例外转化为可回顾的学习信号。ledger 能把临时人工判断沉淀成后续规则演进的燃料，并和影响阈值校准形成闭环。
**Downsides:** 如果记录要求太细，会变成流程负担；需要限制只覆盖真正的高风险例外。
**Confidence:** 79%
**Complexity:** Low-Medium
**Status:** Unexplored

## Rejection Summary

| # | Idea | Reason Rejected |
|---|------|-----------------|
| 1 | 立即把规则系统升级成完整 DSL | 时机过早，且项目路线图里已把 DSL 放到后续里程碑。 |
| 2 | 做一个语义级规则引擎自动判定所有冲突 | 明显越过“脚本不做智力判断”的边界。 |
| 3 | 每次变更都强制自动跑独立 AI review | 成本过高，和分级审查理念冲突。 |
| 4 | 用后台守护进程拦截所有 CLI 动作 | 不够贴合当前 CLI-first / plain-files 仓库形态。 |
| 5 | 把 `tests/` 和 `e2eTest/` 合并成一套规则 | 弱化了当前文档刻意保留的测试层级差异。 |
| 6 | 把所有 Harness 规则都塞回单个 `AGENTS.md` | 会让导航和演进比现在更差，只是把复杂度藏起来。 |
| 7 | 做一个浏览器可视化 dashboard 管规则状态 | 对当前 SSH/CLI-first 用户画像来说太重。 |
| 8 | 给不同 AI CLI 做专属规则适配层 | 与工具链中立原则冲突。 |
| 9 | 自动确认低风险改动 | 与“显式确认”这条核心不变量正面冲突。 |
| 10 | 用 Python 插件替代 markdown 规则文件 | 太重，也损害规则的可读性和可审查性。 |
| 11 | 接 Slack / 外部知识源来动态更新规则 | 不 grounded 于当前仓库和当前问题。 |
| 12 | 给规则系统先做一个聊天式搜索机器人 | 更像后续查询能力，不是当前最大杠杆。 |
| 13 | 引入数据库存规则元数据 | 与 local-first / plain-files 的简洁性不匹配。 |
| 14 | 现在就强制所有规则文件加 YAML frontmatter | 是第 6 条更重、更早、更难收敛的变体。 |
| 15 | 只做“每月人工审查一次” | 比第 2 条和第 7 条幸存者弱，缺乏持续反馈回路。 |
| 16 | 让 LLM 在每次 bug 后自动改写规则 | 风险太高，也破坏规则资产的可审查性。 |
| 17 | 立刻为每个 `.planning/phases/*` 都补一个 phase 规则文件 | 实施成本过大，且下一里程碑尚未正式定义。 |
| 18 | 直接手工清理 legacy 规则目录 | 更像执行任务，不是优先级最高的“改进方向”；第 1、6 条会更系统地解决它。 |

## Session Log

- 2026-04-17: New harness-rules ideation — grounded in the merged design doc, blindspots/rationale doc, current `rules/` reality, and `.planning/PROJECT.md`; 25+ candidate directions collapsed into 7 survivors and 18 explicit rejections.
