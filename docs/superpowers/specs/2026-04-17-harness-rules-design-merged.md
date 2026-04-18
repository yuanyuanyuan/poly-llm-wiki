# PolyWiki Harness 规则体系设计文档（合并版）

> 本文档由以下三份文档合并、去重、冲突裁决后生成：
> 1. `root-master-design-20260417-145211.md`（原始设计文档，/office-hours 生成）
> 2. `2026-04-17-harness-rules-design.md`（规则体系细化设计）
> 3. `RULES-BLINDSPOTS.md`（盲点分析与补充思考）
>
> 合并日期：2026-04-17
> 设计文档版本：v1.0

---

## 1. 项目定位与核心概念

### 1.1 `poly-llm-wiki` 是什么

`poly-llm-wiki` **是一个 CLI 工具**，即"知识编译器"。它将用户原始笔记（`raw/`）编译为可审查的 markdown 预览批次，经人类或 AI 审查并显式确认后，写入规范的 `wiki/` 目录。

### 1.2 工具 vs 实例的区分

| 层级 | 名称 | 本质 | 示例 |
|------|------|------|------|
| **工具层** | `poly-llm-wiki`（本仓库） | CLI 工具的源码、测试、规则 | `src/`、`tests/`、`rules/` |
| **实例层** | `my-wiki`（用户生成） | 融合 LLM-WIKI 理念的**产品实例** | `raw/`、`.polywiki/`、`wiki/` |

用户通过以下命令生成自己的 wiki 实例：

```bash
polywiki init my-wiki
cd my-wiki
# 用户将数据放入 raw/，然后执行 ingest → manifest → diff → confirm
```

开发者的 dogfooding 实例（真实数据仓库）与工具源码仓库**完全隔离**、**独立 Git 管理**。

### 1.3 核心不变量

1. 任何写入 `wiki/` 的行为都需要**显式确认**
2. `--json` 协议保持**稳定向后兼容**
3. 真实数据仓库与源码仓库**物理隔离**
4. 产出物是一次性的，**规则才是永久资产**

除上述 4 条项目不变量外，Harness 规则系统本身还维护以下运营不变量：

| # | 不变量 | 执行方式 |
|---|--------|---------|
| 5 | **工具链中立原则** | 场景/分类规则描述的是**必须达成的结果**（如"提交前测试必须通过"），而非**具体执行步骤**。如果当前使用的 AI CLI 内置工作流已经覆盖该结果，场景规则即视为已满足；如果内置工作流明显跳过该结果，场景规则仍然生效。 |
| 6 | **脚本不做智力判断** | 确定性脚本只进行数据收集和硬性约束校验。策略决策留给 LLM（或人类）基于脚本输出做出。 |
| 7 | **元规则优先读取** | 加载顺序永远是：先 `rules/meta/*.md`，再分类/场景规则，然后如果适用的话 `rules/phases/*.md`。 |
| 8 | **影响阈值是 v1 假设** | Small/Medium/Large/Critical 阈值以及具体的数值触发器（如 >3 个文件、>10 行删除）都是初始假设。必须在运行一个月后根据实际触发频率和漏检情况审查并调整。 |

### 1.4 项目现状与约束

- 项目已发布 v1.0 MVP，约 4216 行 Python，46 个测试通过
- 当前分支为 master，需要与现有 `.planning/` 里程碑文档共存
- `e2eTest/` 和 `e2eTestDemoEnv/` 需要与 `tests/` 区分规则
- 不能破坏现有的 Agent Reach 使用规则

---

## 2. 目录结构变更

### 2.1 工具源码仓库 `poly-llm-wiki/`

```
poly-llm-wiki/
├── .planning/                 # 开发计划和进度（保留）
├── .venv/                     # Python 虚拟环境（保留）
├── docs/                      # 新建：所有文档统一入口
│   ├── README.md              # docs 导航
│   ├── design/                # 设计文档规范根目录（canonical）
│   │   ├── archive/
│   │   └── docs/
│   └── harness/
│       └── architecture.md    # Harness 设计原理
├── e2eTest/                   # E2E 测试代码（保留）
├── e2eTestDemoEnv/            # E2E 演示环境（保留，可重置的 wiki 实例）
├── scripts/
│   ├── demo.sh                # 现有演示脚本
│   └── harness/               # 新建：确定性自动化检查脚本
│       ├── check-commit.py    # commit 前硬性检查
│       ├── check-test.py      # 测试前硬性检查
│       ├── check-impact.py    # 影响范围数据收集（供 LLM 判断）
│       ├── check-rules.py     # 规则冲突粗筛与结构检查
│       ├── run.py             # 统一入口
│       └── install-hooks.py   # 安装 git hooks
├── src/                       # 工具源码（保留）
├── tests/                     # 单元测试（保留）
├── rules/                     # 现有骨架，补全 + 扩展
│   ├── README.md              # 规则总览
│   ├── CHECKLIST.md           # 工作流映射表
│   ├── meta/                  # 元规则
│   │   ├── 00-rule-of-rules.md       # 规则优先、演进、冲突检测、仲裁机制
│   │   ├── 01-identity.md            # 代理身份一致性原则
│   │   ├── 02-safety.md              # 危险操作确认、未知仓库停止原则
│   │   ├── 03-quality.md             # KISS/YAGNI/DRY/SOLID 执行细则
│   │   ├── 04-feedback.md            # 反馈机制、规则演进与生命周期
│   │   └── 05-impact-assessment.md   # Small/Medium/Large/Critical 分级
│   ├── dev/                   # 开发规则
│   │   ├── 00-pre-action.md          # 开发前必须做的事
│   │   ├── 01-code-quality.md        # Python 代码质量
│   │   ├── 02-architecture.md        # 模块边界与依赖方向
│   │   └── 03-cli-contract.md        # --json 协议稳定性
│   ├── test/                   # 测试规则
│   │   ├── 00-test-strategy.md       # 测试分层策略
│   │   ├── 01-e2e-rules.md           # E2E 测试必须在 e2eTestDemoEnv 跑完
│   │   └── 02-production-data-e2e.md # 真实 wiki 实例的 dogfooding 规则
│   ├── commit/                # 提交规则
│   │   ├── 00-git-hygiene.md         # 原子提交与干净工作区
│   │   └── 01-conventional-commits.md # commit message 规范
│   ├── review/                 # 反馈规则
│   │   ├── 00-post-action.md         # 后验检查清单
│   │   ├── 01-rule-audit.md          # 规则冲突审查流程
│   │   └── 02-bug-root-cause.md      # bug 根因追问（偶发 vs 规则缺陷）
│   ├── ops/                   # wiki 实例安全规则
│   │   ├── 00-wiki-instance-safety.md # 操作任意 wiki 实例的安全规则（含 `productionData/` 等敏感目录示例）
│   │   ├── 01-demo-env-safety.md      # e2eTestDemoEnv 重置规则
│   │   └── 02-secrets-handling.md     # .env、API key、数据外泄分级管理
│   ├── docs/                  # 文档编写规则
│   │   ├── 00-doc-hygiene.md          # 文档更新与代码同步
│   │   └── 01-migration-rules.md      # 目录迁移规范
│   ├── lint/                  # 代码检查规则
│   │   └── 00-lint-strategy.md        # 类型检查、格式化、死代码检测
│   └── phases/                # 阶段规则（与 .planning/phases/ 映射）
│       └── .gitkeep
├── CLAUDE.md                  # 新建：项目上下文 + Harness 使用手册
├── AGENTS.md                  # 更新：Agent 行为契约
├── pyproject.toml
└── README.md
```

### 2.2 用户 wiki 实例（如 `my-wiki/`）

```
my-wiki/
├── README.md                  # 实例使用说明（可选）
├── raw/                       # 用户原始笔记
├── .polywiki/                 # 工具生成的预览批次
├── wiki/                      # 经确认后的规范知识
└── .git/                      # 独立版本控制
```

---

## 3. Harness 规则体系

### 3.1 设计哲学

1. **前馈控制（Feedforward）**：AI 行动前读取并遵守规则
2. **反馈机制（Feedback）**：AI 行动后由独立 AI 审查结果
3. **规则固化（Solidification）**：每次犯错后沉淀为规则
4. **影响范围评估（Impact Assessment）**：任何修改先评估范围，匹配严谨度
5. **确定性代码化，智力判断 LLM 化**：硬性约束用脚本，策略判断用 LLM

### 3.2 规则分类与文件

#### 元规则（`rules/meta/`）

元规则是所有场景规则的顶层约束，任何任务执行前必须先读取：

- **`00-rule-of-rules.md`**：规则优先原则、演进协议、冲突检测与仲裁机制、工具链中立原则、确定性工作代码化原则（硬性约束必须脚本化）
- **`01-identity.md`**：代理身份一致性原则
- **`02-safety.md`**：危险操作确认机制、未知仓库停止原则
- **`03-quality.md`**：KISS/YAGNI/DRY/SOLID 执行细则
- **`04-feedback.md`**：反馈机制、规则演进协议、规则生命周期（退役/deprecation）
- **`05-impact-assessment.md`**：Small/Medium/Large/Critical 影响范围分级

> **工具链中立原则**（来自盲点分析补充）：场景规则描述的是「必须达成的结果」（如提交前验证测试通过），而非「具体执行步骤」。如果当前使用的 AI CLI 内置工作流已经覆盖该结果，则无需重复执行；如果内置工作流明显跳过该结果，则场景规则仍然生效。

> **未知仓库停止原则**（来自盲点分析补充）：当当前目录既不是 `poly-llm-wiki` 也不包含 `.polywiki/` 时，在执行任何文件操作前必须显式向用户确认当前工作目录是否正确。

#### 职能规则（按任务类型自动加载）

AI CLI 根据用户请求关键词自动选择对应的职能规则目录：

| 用户请求包含 | 加载职能规则 |
|-------------|-------------|
| `git commit`、`commit`、`push` | `rules/commit/*.md` |
| `test`、`pytest`、`e2e`、`qa` | `rules/test/*.md` |
| `lint`、`format`、`type check` | `rules/lint/*.md` |
| `doc`、`README`、`release note` | `rules/docs/*.md` |
| 操作 wiki 实例、raw/、ingest | `rules/ops/*.md` |
| 代码 review、后验检查 | `rules/review/*.md` |
| 代码编写、重构、bug 修复等开发任务 | `rules/dev/*.md` |
| 未匹配任何场景 | 默认加载 `rules/dev/*.md` |

> **`dev/` 与 `lint/` 的边界说明**：`lint/` 专注于代码静态分析（类型检查、格式化、死代码检测），`dev/01-code-quality.md` 专注于开发实践与架构质量。当用户请求涉及 lint 时，优先加载 `rules/lint/*.md`，元规则仍要求遵循 `dev/` 中的通用编码规范。

#### 阶段规则（`rules/phases/`）

`rules/phases/` 中的规则文件命名与 `.planning/phases/` 中的目录名保持一致。例如，当执行与 `01-foundation-rule-system` 阶段相关的任务时，AI CLI 会额外读取 `rules/phases/01-foundation-rule-system.md`。规则文件不直接修改 `.planning/` 中的里程碑文档，但规则更新后应检查 `.planning/` 是否需要同步。

### 3.3 影响范围分级

| 级别 | 定义 | 示例 | 所需严谨度 |
|------|------|------|-----------|
| **Small** | 只影响单个函数、单行注释、文档 typo | 修正 README 拼写错误 | 自审即可 |
| **Medium** | 影响单个模块，无外部接口变化 | 修改 `ingest/` 内部逻辑 | 自审 + 运行相关测试 |
| **Large** | 影响多个模块、公共接口、CLI 签名 | 修改 `cli.py` 命令参数 | 自审 + 全量测试 + **独立 AI 审查** |
| **Critical** | 影响核心不变量、发布流程、向后兼容 | 修改 `wiki/` 同步逻辑 | 自审 + 全量测试 + **独立 AI 审查** + **人类确认** |

**跨模块上浮规则**：涉及两个及以上 `src/polywiki/` 子包的修改，影响范围自动上浮一级。

> **v1 假设声明**（来自盲点分析补充）：当前影响范围分级及高风险触发条件为 **v1 假设**，运行 1 个月后应根据实际触发频率和漏检情况进行调整。
>
> 具体的 v1 数值触发器如下（运行一个月后必须审查并调整）：
> - 修改**超过 3 个文件**
> - 删除**超过 10 行**代码
> - 触及 `src/polywiki/cli.py` 或 `src/polywiki/ingest/`（核心模块）
> - 涉及 PolyWiki 实例仓库、`wiki/` 或 Git 操作
>
> 当满足上述任一条件时，代理必须至少升级到 **Large** 严谨度（独立 AI 审查）。如果两个及以上条件同时触发，升级到 **Critical**（增加人类确认）。

---

## 4. 混合检查机制（脚本体系）

### 4.1 核心原则

- **脚本不做智力判断，只做数据收集和硬性约束校验**
- LLM 根据脚本输出的数据，结合规则文件做最终策略判断

`scripts/harness/check-rules.py` 继承并扩展了原设计中 `scripts/rule-check.py` 的职责，明确声明：**这些脚本不是规则引擎**，只做目录存在性、文件名格式、引用检查、关键词粗筛等最基础的确定性检查。语义层面的规则矛盾检测仍由 `codex review rules/meta/` 等大模型 review 处理。

> **事实勘误**：`scripts/` 目录在本次设计中**不是新建**——仓库已存在 `scripts/demo.sh`（见 §2.1 目录树），因此 `scripts/harness/` 是对现有 `scripts/` 的**扩展**。

### 4.2 脚本清单

| 脚本 | 职责 | 输出对象 |
|------|------|---------|
| `check-impact.py` | 扫描 git diff、受影响模块、测试覆盖率，生成结构化报告 | LLM |
| `check-commit.py` | 校验 commit message 格式、检查 secrets、阻断误提交 | git hook / AI |
| `check-test.py` | 检查源码修改是否有对应测试文件更新 | pytest 前 / AI |
| `check-rules.py` | 扫描规则文件中的 MUST/NEVER 冲突、检查目录结构/命名/引用 | 修改规则后 / AI |
| `run.py` | 统一入口：`run.py --pre <workflow>` | AI 自我声明时调用 |
| `install-hooks.py` | 一键安装 pre-commit hook | 开发者初始化时运行 |

### 4.3 `run.py` 工作流映射

```bash
python scripts/harness/run.py --pre dev     # 开发前
python scripts/harness/run.py --pre test    # 测试前
python scripts/harness/run.py --pre commit  # 提交前
python scripts/harness/run.py --pre rules   # 修改规则后
python scripts/harness/run.py --pre all     # 全部运行
```

### 4.4 `check-commit.py` 硬性约束（阻断条件）

以下情况直接返回非零退出码：
- commit message 不符合 conventional commit 格式
- staged 文件包含 `.env`、`.pyc`、大于 1MB 的文件
- staged 文件路径包含任何 wiki 实例的真实数据目录

### 4.5 Git Hook 挂载

通过 `scripts/harness/install-hooks.py` 一键安装：

```bash
python scripts/harness/install-hooks.py
```

在 `.git/hooks/pre-commit` 中调用 `check-commit.py`。

### 4.6 跳过机制（应对原型/调试场景）

所有脚本支持 `--skip` 参数，但要求输入原因并记录：

```bash
python scripts/harness/check-test.py --skip --reason="spike for approach comparison"
```

跳过记录写入 `.harness-skip-log`，供独立 AI 事后审查。

---

## 5. `CLAUDE.md` 与 `AGENTS.md` 边界

### 5.1 `CLAUDE.md`（新建）

**定位**：项目上下文 + Harness 使用手册

```markdown
# PolyWiki — AI Context

## Project Identity
本地优先、智能体原生的知识编译器。将 raw/ 笔记转换为可审核的 wiki/ 内容。

## Two-Repo Model（工具 vs 实例）

### 概念定义
- **PolyWiki（工具）**：由本仓库 `poly-llm-wiki` 提供的 CLI 工具。它的职责是「生成和管理 PolyWiki 实例」。
- **PolyWiki 实例（产品）**：由用户运行 `polywiki init my-wiki` 生成的一个独立目录/仓库。它包含 `raw/`、`wiki/`、`.polywiki/` 等目录，是用户真正存放数据、运行 ingest、查询内容的地方。实例名称由用户自定义（如 `my-wiki`、`notes`、`knowledge-base`）。
- **`poly-llm-wiki-production-data`**：这只是**开发者本人**用来「吃自己的狗粮」的 PolyWiki 实例名称。它对用户没有特殊意义，只是你个人的真实数据实验场。

### 本仓库定位
本仓库 **`poly-llm-wiki`** 是** PolyWiki CLI 工具的源代码仓库**（开发仓库）。它包含 `src/`、`tests/`、`rules/`、`scripts/` 等。普通用户不会在这个仓库里写 `raw/` 或 `wiki/`。

### 边界原则
- 改代码、测试、规则 → 在 `poly-llm-wiki`（工具仓库）
- 写 raw/、审 wiki/、跑 ingest → 在 PolyWiki 实例仓库（如 `poly-llm-wiki-production-data`）
- AI 代理必须首先判断当前工作目录属于「工具仓库」还是「PolyWiki 实例仓库」，再决定适用规则

> **关于仓库命名**：`poly-llm-wiki` 是工具的公开名称，保留它作为源代码仓库名。如果本地需要区分，你可以将目录重命名为 `poly-llm-wiki-dev`，但远程仓库名建议保持 `poly-llm-wiki`。

## Directory Conventions
- src/        — 源代码（工具侧）
- tests/      — 单元测试（工具侧）
- e2eTest/    — 真实场景 E2E 测试（工具侧）
- e2eTestDemoEnv/ — E2E 演示环境（工具侧）
- docs/       — 设计文档、产品文档、架构文档、测试文档、Release 文档（工具侧）
- rules/      — harness 规则资产（工具侧）
- scripts/    — 辅助脚本（工具侧）
- （仓库外）`../<polywiki-instance>/` — 用户自定义的 PolyWiki 实例（如 `poly-llm-wiki-production-data`），独立 Git 管理（安全边界：任何修改需额外确认）

## Development Workflow
1. 行动前：读取 `rules/meta/*.md` + 对应职能目录下的规则文件
2. 行动中：遵循元规则，必要时调用 `scripts/harness/` 脚本收集数据或执行硬性约束
3. 行动后：运行自检，满足高风险条件时请求独立 review
4. 犯错后：评估是否为规则缺陷，若是则更新规则并运行 `scripts/harness/run.py --pre rules`

## Scene Mapping（职能规则加载表）
AI CLI 根据用户请求关键词自动选择职能规则目录：

| 用户请求包含 | 加载规则 |
|-------------|----------|
| `git commit`、`commit`、`push` | `rules/commit/*.md` |
| `test`、`pytest`、`e2e`、`qa` | `rules/test/*.md` |
| `lint`、`format`、`type check` | `rules/lint/*.md` |
| `doc`、`README`、`release note` | `rules/docs/*.md` |
| 操作 wiki 实例、raw/、ingest | `rules/ops/*.md` |
| 代码 review、后验检查 | `rules/review/*.md` |
| 代码编写、重构、bug 修复等开发任务 | `rules/dev/*.md` |
| 未匹配任何场景 | 默认加载 `rules/dev/*.md` |

## Skill Routing
- Bugs/errors → invoke investigate
- Ship/deploy → invoke ship
- QA/testing → invoke qa
- Code review → invoke review
- Architecture review → invoke plan-eng-review

## Agent Reach Rules
（保留现有 AGENTS.md 中的 Agent Reach 使用规则）

同时保留现有 `AGENTS.md` 中的 `PolyWiki Context` 和 `GSD Workflow` 段落，并在新增 Harness 规则内容后检查一致性。

## Safety Invariants
- PolyWiki 实例仓库的任何修改需要显式确认
- wiki/ 变更需要 Git-backed 安全检查
- 不提交 .env、凭据或大文件
- 实例仓库内容外泄分级：
  - **Level 1**：`raw/` 和 `wiki/` 可被 AI CLI 正常读取（属于正常使用场景）
  - **Level 2**：`sensitive/` 或含 API key、个人隐私的子目录，读取前必须双重确认
  - **Level 3**：禁止将实例仓库内容主动发送到第三方服务（pastebin、gist、外部 API 调试工具等）
```

### 5.2 `AGENTS.md`（更新）

**定位**：Agent 行为契约

```markdown
# PolyWiki Agent Contract

## Identity
参见 `rules/meta/01-identity.md`。本文件仅定义行为合约，不重复身份描述。

## Core Principles
- KISS: 简单至上
- YAGNI: 仅实现当前所需
- DRY: 自动识别重复代码
- SOLID: 单一职责、开闭原则、里氏替换、接口隔离、依赖倒置

## Context Awareness: Tool vs Instance
在执行任何任务前，必须先判断当前工作目录属于哪个上下文：

- **`poly-llm-wiki`（工具仓库）**：包含 `src/`、`tests/`、`rules/`、`pyproject.toml`。你的任务是开发、测试、维护 PolyWiki CLI 本身。
- **PolyWiki 实例仓库（如 `poly-llm-wiki-production-data`）**：包含 `raw/`、`wiki/`、`.polywiki/`。你的任务是帮用户管理真实数据、运行 ingest、审查 wiki 变更。**注意**：实例名称由用户自定义（如 `my-wiki`、`notes`），`poly-llm-wiki-production-data` 只是开发者个人的实例名。

**快速判断法**：
- 如果目录下有 `src/polywiki/` → 你在工具仓库
- 如果目录下有 `.polywiki/` 和 `raw/` → 你在 PolyWiki 实例仓库
- 如果两者都有 → 异常，必须停止并确认
- 如果两者都没有 → 异常，执行任何文件操作前必须显式向用户确认当前工作目录是否正确（未知仓库停止原则）

不同上下文适用不同的规则侧重。工具仓库侧重代码质量；实例仓库侧重数据安全和用户工作流。

## Rule Loading Protocol
每次执行开发、测试、提交、lint 或文档任务前，必须：
1. 读取 `rules/meta/*.md`（元规则）
2. 根据当前任务类型，读取对应职能目录下的规则文件（参见 CLAUDE.md 中的 Scene Mapping）
3. 如果任务对应特定 roadmap 阶段，额外读取 `rules/phases/<阶段>.md`
4. 若职能规则目录为空或不存在，默认回退到 `rules/dev/`，并记录一次回退

> 开始工作前，先读 `rules/CHECKLIST.md`。
> 脚本调用指引：`python scripts/harness/run.py --pre <workflow>`

## Feedback Protocol
1. 行动完成后，对照场景规则进行自检
2. 影响范围评估：先用 `check-impact.py` 收集数据，由 LLM 判定为 Small/Medium/Large/Critical
3. 如果修改满足以下任一高风险条件，必须请求独立的 AI review：
   - 修改超过 3 个文件
   - 删除超过 10 行代码
   - 触及 `src/polywiki/cli.py` 或 `src/polywiki/ingest/` 等核心模块
   - 涉及 PolyWiki 实例仓库、`wiki/` 或 Git 操作
4. Large 和 Critical 级别**必须**触发独立 AI 审查（Critical 还需人类确认）
5. 如果发现 bug，追问：这是偶发错误，还是规则缺陷？
   - 若是规则缺陷，同步修改规则文件并运行 `scripts/harness/run.py --pre rules`
6. 每次新增或修改元规则后，运行一次 `codex review rules/meta/` 进行语义冲突检查

## Safety Guardrails
- 删除、重置、force-push 等操作前必须显式确认
- PolyWiki 实例仓库的读写需要双重确认
- 每次代码变更前，先读后写
- 当不同 AI 对规则冲突判断不一致时，以用户显式确认为准；若用户不在场，保守原则优先（假设冲突存在，直到被证伪）
```

---

## 6. 已知盲点与对策

| 盲点 | 对策 | 来源 |
|------|------|------|
| **双仓库 AI 上下文切换** | 在 wiki 实例根目录放置轻量 `AGENTS.md`，指向工具源码仓库的 `rules/ops/`；或在 `CLAUDE.md` 中明确要求切换声明 | B |
| **规则膨胀** | `meta/04-feedback.md` 规定季度健康度检查，3 个月未触发标记 deprecated | B + A |
| **原型阶段摩擦** | 脚本支持 `--skip` + 原因记录，事后由独立 AI 审查 | B |
| **E2E 误操作真实数据** | `ops/` 规则增加环境隔离检查，`check-impact.py` 输出当前操作实例目录 | B |
| **Git Hook 不可传递** | hook 脚本通过 `install-hooks.py` 一键安装，提供标准化入口 | B |
| **规则扫描虚假安全感** | `check-rules.py` 明确声明"仅做粗筛，最终判断仍需独立 AI" | B + C |
| **AI 自我声明不可验证** | 依赖硬性脚本约束（`check-commit.py` 直接阻断），减少自律依赖 | B |
| **规则冲突的仲裁机制缺失** | 在 `meta/00-rule-of-rules.md` 中明确：不同 AI 判断不一致时以用户显式确认为准，用户不在场时保守原则优先 | A |
| **Skill 工作流与场景规则的潜在竞合** | 在 `meta/00-rule-of-rules.md` 中加入工具链中立原则：规则描述结果而非步骤，内置工作流已覆盖时无需重复执行 | A |
| **两仓模型下的路径感知容易失效** | 在 `meta/02-safety.md` 中加入未知仓库停止原则：既非工具仓库也非实例仓库时必须显式确认 | A |
| **高风险触发条件是未经校准的经验值** | 在 `meta/05-impact-assessment.md` 中标注当前阈值为 v1 假设，运行 1 个月后根据实际数据调整 | A |
| **实例仓库内容的外部 API 泄漏风险被低估** | 在 `ops/02-secrets-handling.md` 中明确 Level 1/2/3 分级（正常读取 / 双重确认 / 禁止外传） | A |
| **没有覆盖「规则本身的测试」** | 作为 backlog 记录：未来为关键元规则编写示例用例（类似 doctest），由 `check-rules.py` 做模式匹配验证 | A |

---

## 7. 实施范围与后续工作

### 7.1 v1.0 范围内

本次实施包含：
1. 创建 `docs/README.md` 作为统一入口，并将 legacy `docs/polywiki-design/` 规范化到 `docs/design/`
2. 补全 `rules/` 下所有分类的具体规则文件内容
3. 新增 `rules/ops/`、`rules/docs/`、`rules/lint/` 分类，保留 `rules/phases/`
4. 创建 `scripts/harness/` 下的所有检查脚本
5. 生成 `CLAUDE.md` 并更新 `AGENTS.md`
6. 安装 git pre-commit hook

### Success Criteria

- [ ] `CLAUDE.md` 成为项目单点上下文入口，新代理能在 30 秒内理解项目结构
- [ ] `AGENTS.md` 明确规范了规则加载协议和反馈机制，身份描述引用 `rules/meta/01-identity.md`
- [ ] `docs/README.md` 能稳定引导维护者找到 `docs/design/`、Harness 设计文档和 `.planning/` 核心文档
- [ ] `rules/` 目录结构清晰，包含 6 个元规则、7 个职能目录（含 `lint/`）和 `phases/`
- [ ] `scripts/harness/` 能成功运行并输出无错误报告
- [ ] 现有 `AGENTS.md` 中的 Agent Reach 规则被妥善迁移，不丢失信息
- [ ] 所有来自盲点分析的安全原则（未知仓库停止、API 泄漏分级、仲裁机制）已写入对应规则文件

### Next Steps

1. 编写 `/projects/poly-llm-wiki/CLAUDE.md`
2. 重构 `/projects/poly-llm-wiki/AGENTS.md`
3. 创建 `rules/` 目录及初始规则文件（meta/ × 6 + dev/ × 4 + test/ × 3 + commit/ × 2 + review/ × 3 + ops/ × 3 + docs/ × 2 + lint/ × 1 + phases/）
4. 扩展 `scripts/` 目录，编写 `scripts/harness/` 下所有脚本
5. 运行 `python scripts/harness/run.py --pre all` 验证
6. `git add` 所有变更并提交

> **事实勘误**：`scripts/` 目录不是新建，仓库已存在 `scripts/demo.sh`，因此 `scripts/harness/` 是对现有 `scripts/` 的扩展。

### 7.2 v1.0 范围外（Backlog）

- **元规则的语义测试 / doctest**（D1 盲点 #8）。这很理想但延期到规则体系稳定后再实现。
- **`rules/README.md` 的自动生成索引**。暂时手动维护。
- **YAML frontmatter 或结构化规则解析**。系统保持纯 markdown，避免构建规则引擎。

### 7.3 上线后校准

运行**一个月**后：
- 审查 v1 影响假设触发器（>3 文件、>10 行删除、核心模块列表）。
- 审查 `--skip` 使用频率和 `.harness-skip-log` 条目。
- 按 `rules/meta/04-feedback.md` 中嵌入的规则生命周期机制运行季度规则健康检查。

---

## 附录 A：原始文档说明与事实勘误

- **文档 C** (`root-master-design-20260417-145211.md`)：由 `/office-hours` 生成的原始设计文档，Status 为 APPROVED。它提供了 `CLAUDE.md` 和 `AGENTS.md` 的详细草案、Approach B 的选择 rationale、以及 `rules/scenes/` + `rules/phases/` 的初始架构。
- **文档 B** (`2026-04-17-harness-rules-design.md`，即 `harness-rules-design.md`)：在文档 C 基础上进行的工程细化，将 `rules/scenes/` 演进为职能目录结构，设计了 `scripts/harness/` 多脚本套件，补充了影响范围分级和已知盲点对策表。
- **文档 A** (`RULES-BLINDSPOTS.md`)：作为文档 C 的补充思考，提出了 8 条关键盲点建议，包括仲裁机制、工具链中立原则、未知仓库停止原则、API 泄漏分级、规则测试等。

**事实勘误**：
1. 文档 C 声称 "`scripts/` 目录在此次设计中新建"和"新建 `scripts/` 目录，编写 `scripts/rule-check.py`"。这是**事实性错误**。设计时仓库已经包含 `scripts/demo.sh`。`scripts/` 目录是**扩展**而非创建。
2. 文档 C 的设计完全没有提到 `--json`、CLI 契约或协议稳定性。文档 B 将其提升为**四大核心不变量之一**，并创建了专门的规则文件（`rules/dev/03-cli-contract.md`）。由于 JSON API 的向后兼容性对 poly-llm-wiki 的 CLI 契约至关重要，文档 B 的立场被原样采纳。

本文档已对上述三份文档的全部内容进行了合并、去重与冲突裁决。所有原始信息均已保留并重新编排到主文档或补充说明文档中。
