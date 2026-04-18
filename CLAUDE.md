# PolyWiki — AI Context

## Project Identity

PolyWiki 是本地优先、CLI-first、智能体原生的知识编译器。它把经过筛选的 `raw/` 笔记编译成可审查的普通 Markdown 预览，让人类或 AI CLI 先审阅和精炼，再通过显式确认与 Git-backed 安全检查写入规范 `wiki/`。

当前仓库 `poly-llm-wiki` 是 PolyWiki 工具仓，当前里程碑是 `v1.1 Harness 规则体系`：建立 `CLAUDE.md` / `AGENTS.md`、`rules/`、`scripts/harness/` 和相关文档入口，让代理可以安全地区分工具仓与实例仓。v1.1 已完成归档，当前正在规划下一里程碑。

核心价值不变：智能体可以生成和整理预览，人类必须在内容进入规范 `wiki/` 前获得清晰 diff 并显式确认。

## Two-Repo Model（工具 vs 实例）

### 概念定义

- **PolyWiki（工具）**：由本仓库 `poly-llm-wiki` 提供的 CLI 工具。它的职责是开发、测试和维护生成 PolyWiki 实例的工具本身。
- **PolyWiki 实例（产品）**：由用户运行初始化命令生成的独立目录或仓库，通常包含 `.polywiki/`、`raw/`、`wiki/` 等目录，是用户真正存放数据、运行 ingest 和审查内容的地方。实例名称由用户自定义，例如 `my-wiki`、`notes`、`knowledge-base`。
- **`poly-llm-wiki-production-data`**：这只是开发者本人用于 dogfooding 的 PolyWiki 实例名称，不是产品默认名称，也不代表用户实例必须这样命名。

### 边界原则

- 改工具代码、测试、规则、文档：在 `poly-llm-wiki` 工具仓内工作。
- 写入 `raw/`、审查 `wiki/`、运行 ingest：在独立 PolyWiki 实例仓内工作。
- 代理必须先判断当前目录属于工具仓、实例仓还是未知仓库，再决定适用规则。
- 如果当前目录两种特征都没有，视为未知仓库；在任何文件写入、删除、移动或 Git 操作前，必须先向用户显式确认当前工作目录是否正确。

### 快速判断法

- 有 `src/polywiki/`、`pyproject.toml`、`rules/`：通常是 `poly-llm-wiki` 工具仓。
- 有 `.polywiki/` 且包含 `raw/` 或 `wiki/`：通常是 PolyWiki 实例仓。
- 同时出现工具仓与实例仓特征：异常上下文，停止并确认。
- 都没有：未知仓库，停止并确认。

## Directory Conventions

- `src/`：PolyWiki CLI 源码（工具侧）。
- `tests/`：单元测试与回归测试（工具侧）。
- `e2eTest/`：真实工作流 E2E 测试资产（工具侧）。
- `e2eTestDemoEnv/`：可重置的 E2E 演示环境，按工具仓测试资产处理。
- `docs/README.md`：仓库文档统一入口。
- `docs/design/`：设计文档规范根目录。
- `docs/archive/v1.1-harness/`：已归档的 v1.1 Harness 规格与合并设计文档。
- `docs/backlog/`：候选特性与改进想法的存放位置。
- `rules/`：Harness 规则资产；行动前优先读取 `rules/meta/*.md`。
- `rules/meta/05-impact-assessment.md`：影响范围评估的规范元规则。
- `rules/phases/`：与 `.planning/phases/` 对应的阶段补充规则。
- `scripts/`：辅助脚本；`scripts/harness/` 是当前的 deterministic preflight and hook suite，`run.py` 是统一入口，`install-hooks.py` 安装的是当前 clone 的 clone-local Git hooks（安装 `pre-commit` 和 `commit-msg` 钩子）。
- `.planning/`：GSD 规划、需求、路线图、状态和 phase artifacts 的权威来源。
- 仓库外的 PolyWiki 实例：独立 Git 边界，任何 `wiki/` 写入或高风险操作都需要显式确认。

## Development Workflow

1. **定位上下文**：确认当前目录是工具仓、PolyWiki 实例仓还是未知仓库；未知仓库先停止确认。
2. **读取项目状态**：阶段级工作先读 `.planning/PROJECT.md`、`.planning/REQUIREMENTS.md`、`.planning/ROADMAP.md` 和 `.planning/STATE.md`。
3. **加载规则**：先读 `rules/meta/*.md`，再按 Scene Mapping 读取任务对应职能规则；若目录尚未存在或为空，默认回退到 `rules/dev/*.md` 并记录回退；如果当前 roadmap phase 有匹配文件，再额外读取 `rules/phases/<phase>.md`。
4. **执行任务**：保持 retrieval-led reasoning，先读相关文件再修改，尽量做最小且可验证的变更。
5. **使用预检**：需要确定性检查时优先使用 `scripts/harness/`；当前 clone 中存在该套件时，优先运行 `python scripts/harness/run.py --pre <workflow>`。支持 `dev`、`test`、`rules`、`commit`、`all` 五个 workflow。
6. **行动后检查**：按 `rules/meta/05-impact-assessment.md` 运行影响范围判断、自检、测试或文档检查；Large/Critical 或涉及实例仓、`wiki/`、Git 高风险操作时请求更强审查和人类确认。
7. **错误反馈**：如果出错，判断是一次性失误还是规则缺陷；规则缺陷应更新 `rules/` 并在可用时运行 `scripts/harness/run.py --pre rules`。

## Scene Mapping（职能规则加载表）

| 用户请求包含 | 加载规则 |
|-------------|----------|
| `git commit`、`commit`、`push` | `rules/commit/*.md` |
| `test`、`pytest`、`e2e`、`qa` | `rules/test/*.md` |
| `lint`、`format`、`type check` | `rules/lint/*.md` |
| `doc`、`README`、`release note` | `rules/docs/*.md` |
| 操作 wiki 实例、`raw/`、`ingest` | `rules/ops/*.md` |
| 代码 review、后验检查 | `rules/review/*.md` |
| 代码编写、重构、bug 修复等开发任务 | `rules/dev/*.md` |
| 规则修改、规则审计、meta 规则更新 | `rules/review/*.md` + `rules/docs/*.md` |
| 未匹配任何场景 | 默认加载 `rules/dev/*.md` |

> 工具链中立原则：规则描述必须达成的结果，不绑定特定 AI CLI、Skill 或子代理实现。如果当前工具内置工作流已经覆盖同一结果，无需重复执行；如果跳过关键结果，规则仍然生效。

> Phase Rules：当工作直接对应 `.planning/phases/<phase>/` 时，在完成 Scene Mapping 后继续读取 `rules/phases/README.md` 和匹配的 `rules/phases/<phase>.md`。

## Agent Reach Rules

- 通用 Web 检索、最新事实和技术文档优先使用原生 Web Search / Fetch 能力。
- 当任务涉及小红书、微博、抖音、B 站、X/Twitter、Reddit、V2EX、YouTube/B 站字幕、播客转录、微信公众号、RSS 或 GitHub 深度操作时，可使用 Agent Reach 作为增强或 fallback。
- 不确定渠道状态时先运行 `agent-reach doctor`。
- Agent Reach 的临时文件放在 `/tmp/`，持久数据放在 `~/.agent-reach/`，不要写入当前项目 workspace。
- 需要 cookies、API key 或登录态的渠道必须由用户显式提供；不要尝试未授权登录或绕过。

## Safety Invariants

- `wiki/` 写入必须经过显式确认，并依赖 Git-backed 安全检查和可回滚边界。
- PolyWiki 实例仓的任何写入、删除、移动、Git 操作或外部发送动作都必须先说明影响并获得显式确认。
- 删除、重置、force-push、覆盖用户内容、批量移动文件等破坏性操作前必须显式确认。
- 不提交 `.env`、凭据、API key、个人敏感数据、缓存文件或大二进制文件。
- 实例仓内容外泄分级：Level 1 为 `raw/` 和 `wiki/` 的正常 CLI 读取；Level 2 为 `sensitive/` 或含隐私/API key 的目录，读取前需要双重确认；Level 3 为禁止主动上传到第三方 pastebin、gist 或外部调试服务。
- 当不同 AI 或规则对同一场景给出冲突判断时，以用户显式确认为准；用户不在场时，选择保守路径并暂停高风险操作。
