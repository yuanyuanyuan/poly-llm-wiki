# PolyWiki OpenHarness 规则体系设计文档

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

---

## 2. 目录结构变更

### 2.1 工具源码仓库 `poly-llm-wiki/`

```
poly-llm-wiki/
├── .planning/                 # 开发计划和进度（保留）
├── .venv/                     # Python 虚拟环境（保留）
├── docs/                      # 新建：所有文档统一入口
│   ├── README.md              # docs 导航
│   ├── design/                # 由原 polywiki-design/ 迁移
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
│       ├── check-rules.py     # 规则冲突粗筛
│       ├── run.py             # 统一入口
│       └── install-hooks.py   # 安装 git hooks
├── src/                       # 工具源码（保留）
├── tests/                     # 单元测试（保留）
├── rules/                     # 现有骨架，补全 + 扩展
│   ├── README.md              # 规则总览
│   ├── CHECKLIST.md           # 工作流映射表
│   ├── meta/                  # 元规则
│   ├── dev/                   # 开发规则
│   ├── test/                  # 测试规则
│   ├── commit/                # 提交规则
│   ├── review/                # 反馈规则
│   ├── ops/                   # 新建：wiki 实例安全规则
│   └── docs/                  # 新建：文档编写规则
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

```
rules/
├── meta/
│   ├── 00-rule-of-rules.md       # 规则优先、演进、冲突检测
│   ├── 01-impact-assessment.md   # Small/Medium/Large/Critical 分级
│   └── 02-rule-lifecycle.md      # 规则退役与健康度检查
├── dev/
│   ├── 00-pre-action.md          # 开发前必须做的事
│   ├── 01-code-quality.md        # Python 代码质量
│   ├── 02-architecture.md        # 模块边界与依赖方向
│   └── 03-cli-contract.md        # --json 协议稳定性
├── test/
│   ├── 00-test-strategy.md       # 测试分层策略
│   ├── 01-e2e-rules.md           # E2E 测试必须在 e2eTestDemoEnv 跑完
│   └── 02-production-data-e2e.md # 真实 wiki 实例的 dogfooding 规则
├── commit/
│   ├── 00-git-hygiene.md         # 原子提交与干净工作区
│   └── 01-conventional-commits.md # commit message 规范
├── review/
│   ├── 00-post-action.md         # 后验检查清单
│   ├── 01-rule-audit.md          # 规则冲突审查流程
│   └── 02-bug-root-cause.md      # bug 根因追问（偶发 vs 规则缺陷）
├── ops/
│   ├── 00-wiki-instance-safety.md # 操作任意 wiki 实例的安全规则
│   ├── 01-demo-env-safety.md      # e2eTestDemoEnv 重置规则
│   └── 02-secrets-handling.md     # .env、API key 管理
└── docs/
    ├── 00-doc-hygiene.md          # 文档更新与代码同步
    └── 01-migration-rules.md      # 目录迁移规范
```

### 3.3 影响范围分级

| 级别 | 定义 | 示例 | 所需严谨度 |
|------|------|------|-----------|
| **Small** | 只影响单个函数、单行注释、文档 typo | 修正 README 拼写错误 | 自审即可 |
| **Medium** | 影响单个模块，无外部接口变化 | 修改 `ingest/` 内部逻辑 | 自审 + 运行相关测试 |
| **Large** | 影响多个模块、公共接口、CLI 签名 | 修改 `cli.py` 命令参数 | 自审 + 全量测试 + **独立 AI 审查** |
| **Critical** | 影响核心不变量、发布流程、向后兼容 | 修改 `wiki/` 同步逻辑 | 自审 + 全量测试 + **独立 AI 审查** + **人类确认** |

**跨模块上浮规则**：涉及两个及以上 `src/polywiki/` 子包的修改，影响范围自动上浮一级。

---

## 4. 混合检查机制（脚本体系）

### 4.1 核心原则

- **脚本不做智力判断，只做数据收集和硬性约束校验**
- LLM 根据脚本输出的数据，结合规则文件做最终策略判断

### 4.2 脚本清单

| 脚本 | 职责 | 输出对象 |
|------|------|---------|
| `check-impact.py` | 扫描 git diff、受影响模块、测试覆盖率，生成结构化报告 | LLM |
| `check-commit.py` | 校验 commit message 格式、检查 secrets、阻断误提交 | git hook / AI |
| `check-test.py` | 检查源码修改是否有对应测试文件更新 | pytest 前 / AI |
| `check-rules.py` | 扫描规则文件中的 MUST/NEVER 冲突 | 修改规则后 / AI |
| `run.py` | 统一入口：`run.py --pre <workflow>` | AI 自我声明时调用 |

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

**核心章节**：
1. 项目定位：`poly-llm-wiki` 是工具，用户 `init` 生成 wiki 实例
2. 核心不变量
3. AI 工作流：如何读取规则、调用脚本、评估影响、执行反馈
4. 关键目录说明
5. 外部引用（`.planning/PROJECT.md`、`rules/CHECKLIST.md`、`AGENTS.md`）

### 5.2 `AGENTS.md`（更新）

**定位**：Agent 行为契约

**保留并整合**：
- Agent Reach 使用规则
- E2E 测试规则（`e2eTest/` 要求）
- PolyWiki 上下文引用
- GSD 工作流偏好

**新增**：
- Harness 规则引用入口："开始工作前，先读 `rules/CHECKLIST.md`"
- 脚本调用指引：`scripts/harness/run.py --pre <workflow>`
- 工具 vs 实例的上下文切换声明

---

## 6. 已知盲点与对策

| 盲点 | 对策 |
|------|------|
| **双仓库 AI 上下文切换** | 在 wiki 实例根目录放置轻量 `AGENTS.md`，指向工具源码仓库的 `rules/ops/`；或在 `CLAUDE.md` 中明确要求切换声明 |
| **规则膨胀** | `meta/02-rule-lifecycle.md` 规定季度健康度检查，3 个月未触发标记 deprecated |
| **原型阶段摩擦** | 脚本支持 `--skip` + 原因记录，事后由独立 AI 审查 |
| **E2E 误操作真实数据** | `ops/` 规则增加环境隔离检查，`check-impact.py` 输出当前操作实例目录 |
| **Git Hook 不可传递** | hook 脚本放入 `scripts/git-hooks/pre-commit`，提供一键安装命令 |
| **规则扫描虚假安全感** | `check-rules.py` 明确声明"仅做粗筛，最终判断仍需独立 AI" |
| **AI 自我声明不可验证** | 依赖硬性脚本约束（`check-commit.py` 直接阻断），减少自律依赖 |

---

## 7. 实施范围

本次实施包含：
1. 创建 `docs/` 目录，迁移 `polywiki-design/` → `docs/design/`
2. 补全 `rules/` 下所有分类的具体规则文件内容
3. 新增 `rules/ops/` 和 `rules/docs/` 分类
4. 创建 `scripts/harness/` 下的所有检查脚本
5. 生成 `CLAUDE.md` 并更新 `AGENTS.md`
6. 安装 git pre-commit hook

---

*设计文档版本：v1.0*  
*日期：2026-04-17*
