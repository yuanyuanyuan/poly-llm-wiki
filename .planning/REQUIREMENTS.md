# 需求：PolyWiki v1.1 Harness 规则体系

**定义日期：** 2026-04-17
**核心价值：** 一个智能体可以将笔记编译成纯 markdown 预览，人类可以在任何内容进入规范 wiki 之前对其进行审查并显式批准。
**里程碑目标：** 为 `poly-llm-wiki` 建立一套可读、可执行、可校验的 Harness 规则体系，确保代理在工具仓与实例仓之间安全工作，并将关键流程约束沉淀为长期资产。

## v1.1 需求

### 文档与代理入口

- [x] **DOCS-01**：新代理可以通过 `CLAUDE.md` 在 30 秒内理解工具仓 / 实例仓边界、目录约定、规则加载顺序和安全不变量。
- [x] **DOCS-02**：代理可以通过 `AGENTS.md` 获得简洁的行为契约，并引用 `rules/meta/01-identity.md` 而不是重复定义身份说明。
- [x] **DOCS-03**：维护者可以在 `docs/` 统一入口下找到 Harness 设计文档，并完成 `polywiki-design/` → `docs/design/` 的迁移及内部链接更新。

### 规则资产与安全模型

- [x] **RULE-01**：代理在行动前先读取 `rules/meta/*.md`，再按任务类型加载对应职能规则目录，目录缺失时回退到 `rules/dev/`。
- [x] **RULE-02**：维护者可以在 `rules/` 中找到 6 个元规则、7 个职能目录和 `phases/` 映射骨架，覆盖 `dev`、`test`、`commit`、`review`、`ops`、`docs`、`lint` 场景。
- [x] **RULE-03**：代理可以根据当前 roadmap 阶段额外加载 `rules/phases/<阶段>.md`，并在规则更新后检查 `.planning/` 是否需要同步。
- [x] **SAFE-01**：代理在未知仓库、wiki 实例仓库或高风险目录前必须触发显式确认，并保留工具仓 vs 实例仓的双仓模型边界。
- [x] **SAFE-02**：代理可以依据 `Small` / `Medium` / `Large` / `Critical` 影响分级升级验证强度，并把当前阈值标记为待校准的 v1 假设。
- [x] **SAFE-03**：当规则冲突或多 AI 判断不一致时，系统遵循“用户显式确认优先，否则保守原则优先”的仲裁机制。

### 自动化与护栏

- [x] **AUTO-01**：维护者可以运行 `python scripts/harness/run.py --pre <workflow>`，收集开发、测试、提交和规则修改前所需的确定性检查结果。
- [x] **AUTO-02**：`scripts/harness/check-commit.py` 可以在提交前阻断 secrets、wiki 实例数据误提交和其他明确禁止的提交条件。
- [x] **AUTO-03**：维护者可以通过 `scripts/harness/install-hooks.py` 一键安装 pre-commit hook，并在跳过检查时记录原因。
- [x] **QUAL-01**：`scripts/harness/check-rules.py` 能对规则目录结构、文件命名、引用完整性和 `MUST` / `NEVER` 粗筛给出无状态检查结果，而不实现规则引擎。
- [x] **QUAL-02**：维护者可以运行 `python scripts/harness/run.py --pre all` 完整检查 `rules/`、`docs/`、`scripts/harness/` 的健康状态，并获得清晰的失败输出。

## 后续需求

### 规则增强

- **RULEX-01**：为关键元规则补充 doctest-like 语义示例或关键词回归测试。
- **RULEX-02**：自动生成或校验 `rules/CHECKLIST.md`，减少手工维护成本。
- **RULEX-03**：在规则体系稳定后，评估是否引入结构化 frontmatter 或更强的规则索引能力。

## 不在范围内

| 功能 | 原因 |
|---------|--------|
| 完整规则引擎 | 当前阶段只做确定性检查，不引入需要持续维护的语义执行器 |
| 运行时强制拦截所有 AI 行为 | 除 pre-commit 等硬护栏外，仍以规则读取 + 预检脚本为主 |
| 扩展 `init` / `ingest` / `confirm` 等现有 CLI 功能 | 本里程碑聚焦 Harness 规则体系，而非新增 PolyWiki 终端能力 |
| 重写 Agent Reach 使用策略 | 只迁移并保留现有约束，不改变既有检索路径 |

## 可追溯性

| 需求 | 阶段 | 状态 |
|-------------|-------|--------|
| DOCS-01 | 第 6 阶段 | Complete |
| DOCS-02 | 第 6 阶段 | Complete |
| DOCS-03 | 第 6 阶段 | Complete |
| RULE-01 | 第 7 阶段 | Complete |
| RULE-02 | 第 7 阶段 | Complete |
| RULE-03 | 第 7 阶段 | Complete |
| SAFE-01 | 第 7 阶段 | Complete |
| SAFE-02 | 第 7 阶段 | Complete |
| SAFE-03 | 第 7 阶段 | Complete |
| AUTO-01 | 第 8 阶段 | Complete |
| AUTO-02 | 第 8 阶段 | Complete |
| AUTO-03 | 第 8 阶段 | Complete |
| QUAL-01 | 第 8 阶段 | Complete |
| QUAL-02 | 第 8 阶段 | Complete |

**覆盖度：**
- v1.1 需求：共 14 项
- 已映射到阶段：14
- 未映射：0 ✓

---
*需求定义日期：2026-04-17*
*最后更新：2026-04-18，第 8 阶段完成后*
