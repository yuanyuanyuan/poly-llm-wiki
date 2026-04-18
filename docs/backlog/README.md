# Backlog

本目录存放已评估但**尚未纳入 `.planning/` phase** 的候选特性与改进想法。这些文档具有产品或技术价值，待未来 milestone 定义时评审和安排。

## 当前 Backlog

### 1. Feedback Shadow Registry

- **需求文件：** `2026-04-15-feedback-shadow-registry-requirements.md`
  - **来源：** `docs/archive/v1.1-ideation/2026-04-15-polywiki-ideation-v2.md` 中的 #1 排名想法（92% 置信度）
  - **状态：** 需求已明确，但尚未安排到任何 `.planning/` phase
- **实施计划：** `2026-04-15-001-feat-feedback-shadow-registry-plan.md`
  - **状态：** 5 个 unit 已编写，但尚未安排实施
- **与 ROADMAP 候选方向的映射：** 可独立作为 `FBSR-01` 候选，或合并到 `UNDO-01`（撤销/恢复）或 `DSL-01`（规则演进）方向
- **核心内容：** Diff Capture Engine → Pattern Store & Inheritance → Heuristic Pattern Extractor → Hint Injection for Ingest → CLI Feedback Commands

### 2. Harness Rules Improvement Ideation

- **文件：** `2026-04-17-polywiki-harness-rules-ideation.md`
- **来源：** v1.1 Harness 交付后的后续改进思考
- **状态：** 7 个排名想法，部分被 `RULES-BLINDSPOTS` 引用为 backlog 项，但尚未安排
- **与 ROADMAP 候选方向的映射：**
  - #1 Harness Coverage Matrix → 可合并到 `DIST-01`（发布自动化）或作为独立质量改进
  - #2 Impact Calibration Ledger → 可与 `FBSR-01` 或运行时遥测结合
  - #3 Rule Doctest / Scenario Fixtures → 技术债务，建议优先安排
  - #4 Workspace Identity Handshake → 可合并到 `MCP-01`（工具集成）
  - #5 Sensitivity Ladder → 安全基线改进
  - #6 Rule Inventory Compiler → 文档自动化，低优先级
  - #7 Waiver & Arbitration Ledger → 治理机制，待需求明确后安排
