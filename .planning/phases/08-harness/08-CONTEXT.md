# Phase 8: Harness 脚本与验证护栏 - Context

**Gathered:** 2026-04-18
**Status:** Ready for planning

<domain>
## Phase Boundary

本阶段负责在现有 `rules/`、`docs/` 和 `.planning/` 资产之上，补齐 `scripts/harness/` 的确定性检查脚本、统一 `run.py --pre <workflow>` 入口，以及 Git hook 安装流程，让 Harness 体系具备基本自动化护栏。

本阶段不实现规则引擎、不重写现有 PolyWiki 产品能力，也不放宽工具仓 / 实例仓边界与 `wiki/` 显式确认不变量。

</domain>

<decisions>
## Implementation Decisions

### 脚本套件范围
- **D-01:** Phase 8 一次性交付完整 `scripts/harness/` 六件套：`check-impact.py`、`check-commit.py`、`check-test.py`、`check-rules.py`、`run.py`、`install-hooks.py`，而不是只做最小四件套。
- **D-02:** `run.py` 作为唯一统一入口，明确支持 `--pre dev`、`test`、`commit`、`rules`、`all` 五种模式；`all` 代表完整健康检查，不另起第二套接口。

### Hook 安装与提交边界
- **D-03:** `install-hooks.py` 保持“一键安装”体验，但实际至少安装 `pre-commit` 与 `commit-msg` 两类 hook：前者负责 staged 边界与禁止提交项，后者负责 conventional commit 格式校验。
- **D-04:** `check-commit.py` 负责提交前硬阻断，不能放宽明确禁止条件；至少覆盖 secrets / 凭据、实例仓真实数据误提交、缓存或超大文件，以及其他已在设计文档和规则中声明的明确禁止边界。

### 跳过与审计语义
- **D-05:** `--skip --reason` 保留为原型 / 调试场景的显式逃生口，但只适用于 advisory / preflight 类检查，不作为硬阻断项的通用绕过机制。
- **D-06:** 所有跳过都必须要求理由并写入 `.harness-skip-log`，供后续独立 AI 或人工审查。
- **D-07:** secrets、实例数据误提交、以及提交边界中的明确禁止项不能通过 `--skip` 绕过。

### 运行策略与报告
- **D-08:** `python scripts/harness/run.py --pre all` 应尽可能执行完整适用检查并统一汇总结果，再以清晰的通过 / 失败报告和非零退出码表达失败，而不是遇到首个错误就静默中断。
- **D-09:** 单工作流模式（`dev` / `test` / `commit` / `rules`）仍遵循同一汇总风格，保持输出语义一致，便于人类和 agent 读取。

### 规则检查边界
- **D-10:** `check-rules.py` 只做无状态、确定性的结构检查：规则目录结构、文件命名、引用完整性，以及 `MUST` / `NEVER` 关键词粗筛；不实现语义规则引擎，不引入需要长期维护的解析层。

### the agent's Discretion
- `scripts/harness/` 内部模块拆分、公共 helper 命名和 CLI 参数解析实现方式
- 每个检查器的具体输出字段，只要能支撑清晰失败报告且不引入新的稳定对外协议负担
- `tests/` 下 harness 测试文件的精确命名与拆分方式

</decisions>

<specifics>
## Specific Ideas

- 用户明确表示“不需要聊，按照你建议来处理”，因此本文件直接采用讨论阶段的推荐默认值。
- “一键安装 hook” 指用户只运行一次 `python scripts/harness/install-hooks.py`；脚本内部可以同时管理多个 Git hook，而不要求用户分别安装。
- 跳过机制的目标是留下审计痕迹，而不是提供对硬性护栏的静默豁免。

</specifics>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### 里程碑与需求
- `.planning/PROJECT.md` — 当前里程碑目标、核心价值、Git-backed 安全不变量与 Phase 8 背景
- `.planning/REQUIREMENTS.md` — `AUTO-01`、`AUTO-02`、`AUTO-03`、`QUAL-01`、`QUAL-02` 的正式需求边界
- `.planning/ROADMAP.md` — Phase 8 的目标、成功标准、依赖和 canonical refs
- `.planning/STATE.md` — 当前里程碑位置与 Phase 8 planning 前状态

### 前序阶段决策
- `.planning/phases/07-rules-safety-model/07-CONTEXT.md` — Phase 7 已锁定的规则树结构、安全模型和“脚本不是规则引擎”边界
- `.planning/phases/06-docs-agent-contract/06-CONTEXT.md` — `AGENTS.md` / `CLAUDE.md` / `docs/` 入口契约，Phase 8 需要兑现其脚本路径承诺

### Harness 设计
- `docs/superpowers/specs/2026-04-17-harness-rules-design-merged.md` — `scripts/harness/` 目录结构、`run.py --pre` 映射、skip 机制和 hook 设计的权威来源
- `docs/RULES-BLINDSPOTS-and-rationale.md` — 关于强制阻断、脚本边界、AI 自觉性单点故障和 Phase 8 责任范围的 rationale

### 当前仓库入口
- `AGENTS.md` — 已把 `scripts/harness/run.py --pre <workflow>` 作为脚本存在后的默认预检入口
- `CLAUDE.md` — 已声明 `scripts/harness/` 是 Phase 8 的确定性预检与 hook 套件位置
- `rules/README.md` — 当前规则树总览，Phase 8 脚本需要与既有目录结构保持一致

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `scripts/demo.sh` — 当前仓库唯一已存在的脚本，展示了 repo 内脚本的 shebang、参数解析、Python 入口调用和临时工作区习惯
- `tests/test_confirm_cli.py` — 已有通过 `.git/hooks/pre-commit` 制造提交失败并验证 Git 回滚的测试模式，可复用到 hook / commit guardrail 场景
- `tests/conftest.py` — 现有 pytest 约定使用 `src/` 注入，新增 harness 测试应沿用相同入口
- `rules/meta/*.md`、`rules/commit/*.md`、`rules/test/*.md`、`rules/lint/*.md` — Harness 脚本要读取 / 映射的真实规则资产与工作流边界

### Established Patterns
- 仓库已明确采用“确定性脚本做 guardrails、语义判断留给 LLM / 人类”的模式；Phase 8 不能越界成规则引擎
- repo 倾向于为单一行为写 focused pytest，而不是把所有场景塞进一个大而全的测试文件
- `scripts/` 目前保持极简；新增 `scripts/harness/` 应是外科式扩展，而不是重构整个脚本体系

### Integration Points
- 新目录：`scripts/harness/`
- 统一入口：`python scripts/harness/run.py --pre <workflow>`
- Git 集成点：`.git/hooks/` 由 `install-hooks.py` 写入或更新
- 文档 / 规则对齐点：`AGENTS.md`、`CLAUDE.md`、`docs/superpowers/specs/2026-04-17-harness-rules-design-merged.md`、`rules/` 目录
- 测试对齐点：`tests/` 下新增 harness 相关单测 / 集成测试，复用现有 temp repo / Git fixture 风格

</code_context>

<deferred>
## Deferred Ideas

- 规则 doctest-like 示例 / 语义回归测试 —— 保持 backlog，属于 Phase 8 之后的增强项
- `rules/CHECKLIST.md` 自动生成或校验 —— 已在 `RULEX-02` 中记录，当前 phase 不扩 scope
- 结构化 frontmatter、规则索引增强或完整规则引擎 —— 继续明确排除在本阶段之外

</deferred>

---

*Phase: 08-harness*
*Context gathered: 2026-04-18*
