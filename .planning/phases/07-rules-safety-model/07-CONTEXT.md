# Phase 7: 规则资产与安全模型 - Context

**Gathered:** 2026-04-18
**Status:** Ready for planning
**Source:** Phase 6 artifacts + roadmap/requirements + Harness design docs

<domain>
## Phase Boundary

本阶段负责把 Phase 6 建立的文档入口与代理契约，扩展为真实可读取的 `rules/` 规则资产：补齐 6 个元规则、7 个职能规则目录和 `rules/phases/` 映射骨架，并把未知仓库停止、工具仓 / 实例仓边界、影响分级、冲突仲裁、工具链中立原则等安全模型写入对应规则文件。

本阶段**不**实现 `scripts/harness/` 自动化脚本、pre-commit hook 或 `check-rules.py`；这些属于 Phase 8。本阶段可以引用未来脚本路径，但必须明确脚本缺失在 Phase 7 内不是阻塞条件。

</domain>

<decisions>
## Implementation Decisions

### 规则树目标形态
- **D-01:** 采用 6 元规则框架：`00-rule-of-rules.md`、`01-identity.md`、`02-safety.md`、`03-quality.md`、`04-feedback.md`、`05-impact-assessment.md`。
- **D-02:** Phase 6 临时存在的 `rules/meta/01-impact-assessment.md` 需要在 Phase 7 中规范化为 `rules/meta/05-impact-assessment.md`，并同步更新 `AGENTS.md`、`CLAUDE.md`、`rules/README.md`、`rules/CHECKLIST.md` 中的引用。
- **D-03:** 职能目录采用 `dev/`、`test/`、`commit/`、`review/`、`ops/`、`docs/`、`lint/` 七类，而不是 `rules/scenes/*.md` 单文件模型。
- **D-04:** `rules/phases/` 保留，用于与 `.planning/phases/` 建立轻量映射；本阶段只需要骨架和当前 Phase 7 规则，不需要为所有历史 phase 生成完整规则。

### 安全模型与仲裁
- **D-05:** 未知仓库停止原则写入 `rules/meta/02-safety.md`，并在 `rules/ops/00-wiki-instance-safety.md` 中补充实例仓执行细则。
- **D-06:** 用户显式确认优先、用户不在场时保守原则优先的仲裁机制写入 `rules/meta/00-rule-of-rules.md`。
- **D-07:** 影响分级写入 `rules/meta/05-impact-assessment.md`，包含 Small / Medium / Large / Critical、跨模块上浮、v1 假设阈值和 1 个月校准说明。
- **D-08:** 实例仓内容外泄 Level 1 / Level 2 / Level 3 分级写入 `rules/ops/02-secrets-handling.md`，并保持与 `CLAUDE.md` Safety Invariants 一致。

### 工具链与脚本边界
- **D-09:** 所有规则描述必须达成的结果，而不是绑定某个 AI CLI、Skill 或 subagent。工具链中立原则写入 `rules/meta/00-rule-of-rules.md`。
- **D-10:** Phase 7 可以在规则中引用 `scripts/harness/run.py --pre <workflow>`，但必须说明 Phase 8 前该脚本可能尚未存在，不应阻塞规则资产落地。
- **D-11:** 规则文件可包含轻量版本/状态说明，但本阶段不引入结构化 frontmatter 或规则引擎。

### the agent's Discretion
- 各规则文件的精确段落顺序和语气。
- 每个职能目录的最小可用内容深度，只要覆盖设计文档列出的职责与安全边界。
- 是否创建 `rules/phases/README.md` 之外的当前阶段规则文件；建议至少创建 `rules/phases/07-rules-safety-model.md` 作为映射示例。

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Phase 7 Scope
- `.planning/PROJECT.md` — 当前里程碑目标、核心价值和关键不变量。
- `.planning/REQUIREMENTS.md` — `RULE-01`、`RULE-02`、`RULE-03`、`SAFE-01`、`SAFE-02`、`SAFE-03` 的正式需求。
- `.planning/ROADMAP.md` — Phase 7 的目标、成功标准和依赖。
- `.planning/phases/06-docs-agent-contract/06-VERIFICATION.md` — Phase 6 已交付的文档入口与代理契约边界。

### Harness Design
- `docs/superpowers/specs/2026-04-17-harness-rules-design-merged.md` — 规则树目标结构、职能目录、影响分级和安全模型的权威设计。
- `docs/RULES-BLINDSPOTS-and-rationale.md` — ADR、盲点、工具链中立、未知仓库停止、仲裁机制和 v1 假设的 rationale。

### Existing Assets
- `AGENTS.md` — 当前简洁运行时合同，Phase 7 需要与最终规则路径保持一致。
- `CLAUDE.md` — 当前详细 AI context 手册，Scene Mapping 与 Safety Invariants 需要与规则树保持一致。
- `rules/README.md` — 当前规则总览，Phase 7 需要改成完整目录索引。
- `rules/CHECKLIST.md` — 当前工作流映射，Phase 7 需要改成 7 职能目录加载入口。
- `rules/meta/00-rule-of-rules.md` — 现有规则优先与演进骨架。
- `rules/meta/01-identity.md` — Phase 6 新增身份锚点。
- `rules/meta/01-impact-assessment.md` — Phase 6 前遗留影响分级文件，Phase 7 需要规范化为 `05-impact-assessment.md`。

</canonical_refs>

<specifics>
## Specific Ideas

- 优先规划一个“元规则规范化”计划，先解决 `01-impact-assessment.md` 与 `01-identity.md` 编号冲突。
- 再规划一个“职能目录补齐”计划，批量创建 `dev/`、`test/`、`commit/`、`review/`、`ops/`、`docs/`、`lint/` 的最小规则资产。
- 最后规划一个“phases 映射与跨文档一致性”计划，确保 `AGENTS.md`、`CLAUDE.md`、`rules/README.md`、`rules/CHECKLIST.md` 使用一致路径和术语。
- `scripts/harness/` 的真实实现、hook 安装和可执行 preflight 保留给 Phase 8。

</specifics>

<deferred>
## Deferred Ideas

- `scripts/harness/` 套件实现、`run.py`、`install-hooks.py`、pre-commit hook — Phase 8。
- 规则 doctest / 语义回归测试 — backlog / Phase 8+。
- `rules/CHECKLIST.md` 自动生成 — backlog。
- 结构化 frontmatter 或规则索引自动化 — 规则规模增长后再评估。

</deferred>

---

*Phase: 07-rules-safety-model*
*Context gathered: 2026-04-18*
