# Harness 规则体系：盲点分析与设计 rationale

> 本文档是 `2026-04-17-harness-rules-design-merged.md` 的补充说明，记录设计过程中的关键盲点、架构决策 rationale、未决问题及待验证假设。
>
> 由以下三份文档合并生成：
> 1. `RULES-BLINDSPOTS.md`（盲点分析）
> 2. `root-master-design-20260417-145211.md`（原始设计文档中的 Approach  rationale）
> 3. `2026-04-17-harness-rules-design.md`（细化设计中的 Open Questions）
>
> 合并日期：2026-04-17
>
> 2026-04-18 状态更新：Phase 8 已交付 `scripts/harness/` 六件套：`check-impact.py`、`check-commit.py`、`check-test.py`、`check-rules.py`、`run.py`、`install-hooks.py`。当前 backlog 仍保留规则 doctest / semantic regression；Git hooks 通过 `install-hooks.py` 写入当前 clone 的 `.git/hooks/`，因此是 clone-local，必须按 clone 单独安装。

---

## 第一部分：Harness 规则体系盲点分析

> 原始来源：`RULES-BLINDSPOTS.md`，由 /office-hours 生成于 2026-04-17，作为 `root-master-design-20260417-145211.md` 的补充思考。

### 1. 规则冲突的仲裁机制缺失

**问题**：当不同 AI 对规则冲突判断不一致时，没有定义最终裁判。

**建议**：在 `rules/meta/04-feedback.md` 中加入——
> 当不同 AI 对规则冲突判断不一致时，以用户显式确认为准；若用户不在场，保守原则优先（假设冲突存在，直到被证伪）。

**裁决状态**：✅ 已采纳。原始建议目标文件为 `meta/04-feedback.md`，合成后统一归入 `meta/00-rule-of-rules.md`；仲裁条款已写入主文档的 `meta/00-rule-of-rules.md` 和 `AGENTS.md` 的 Safety Guardrails 中。

---

### 2. Skill 工作流与场景规则的潜在竞合

**问题**：AI CLI（如 gstack skill）的内置工作流可能与场景规则中的步骤重叠或冲突。

**建议**：在 `rules/meta/*.md` 中加入——
> **工具链中立原则**：场景规则描述的是「必须达成的结果」（如提交前验证测试通过），而非「具体执行步骤」。如果当前使用的 AI CLI 内置工作流已经覆盖该结果，则无需重复执行；如果内置工作流明显跳过该结果，则场景规则仍然生效。

**裁决状态**：✅ 已采纳。原始建议目标文件为 `meta/*.md`，合成后统一归入 `meta/00-rule-of-rules.md`；工具链中立原则已写入主文档的 `meta/00-rule-of-rules.md`。

---

### 3. 两仓模型下的路径感知容易失效

**问题**：当用户在既非工具仓库也非实例仓库的目录下启动会话时，代理可能错误地应用 `dev.md`。

**建议**：在 `rules/meta/02-safety.md` 中加入——
> **未知仓库停止原则**：当当前目录既不是 `poly-llm-wiki` 也不包含 `.polywiki/` 时，在执行任何文件操作前必须显式向用户确认当前工作目录是否正确。

**裁决状态**：✅ 已采纳。未知仓库停止原则已写入主文档的 `meta/02-safety.md` 和 `AGENTS.md` 的快速判断法中。

---

### 4. 规则资产没有折旧/退役机制

**问题**：规则只增不减，最终可能积压成过时的 legacy 约束。

**建议**：在 `rules/README.md` 中引入版本标签（如 `version: 1.0`），并约定——
> 当规则与当前代码架构明显不符且连续 3 个月未被触发时，应标记为 DEPRECATED，由独立 AI review 确认后删除。

**裁决状态**：✅ 已采纳（内容整合）。规则退役机制已写入主文档的 `meta/04-feedback.md`，与 `02-rule-lifecycle.md` 的内容合并。`rules/README.md` 的版本标签建议作为可选增强项，暂不纳入本次强制实施范围，但鼓励在规则体系稳定后补充。

---

### 5. 高风险触发条件是未经校准的经验值

**问题**：「>3 个文件、删>10 行、核心模块、productionData/Git」等阈值是合理猜测，但未经过本项目验证。

**建议**：在 `rules/meta/04-feedback.md` 中标记——
> 以下触发条件为 **v1 假设**，运行 1 个月后根据实际触发频率和漏检情况调整。

**裁决状态**：✅ 已采纳。原始建议目标文件为 `meta/04-feedback.md`，合成后统一归入 `meta/05-impact-assessment.md`；v1 假设声明已写入主文档的 `meta/05-impact-assessment.md`。

---

### 6. AI CLI 的「自觉性」是单点故障

**问题**：规则执行完全依赖 AI 代理自觉读取，没有失效保护。

**建议**：探索让 `scripts/rule-check.py` 增加一个**被动检查功能**（如通过 git pre-commit 钩子），在每次 commit 前验证规则体系的基本健康状态。

**裁决状态**：✅ 已实施。Phase 8 已交付 `scripts/harness/check-commit.py` 与 `scripts/harness/install-hooks.py`；pre-commit / commit-msg 硬护栏已可用，但 hook 安装仍需每个 clone 单独运行一次。

---

### 7. 实例仓库内容的外部 API 泄漏风险被低估

**问题**：AI CLI 的默认行为就是将工作目录内容发送到远端模型服务器。

**建议**：在 `ops/02-secrets-handling.md` 中明确分级——
- **Level 1**：实例仓库中的 `raw/` 和 `wiki/` 可被 AI CLI 正常读取（属于正常使用场景）
- **Level 2**：`sensitive/` 或含 API key、个人隐私的子目录，读取前必须双重确认
- **Level 3**：禁止将实例仓库内容主动发送到第三方服务（pastebin、gist、外部 API 调试工具等）

**裁决状态**：✅ 已采纳。Level 1/2/3 分级已写入主文档的 `CLAUDE.md` Safety Invariants 和 `ops/02-secrets-handling.md` 规划内容中。

---

### 8. 没有覆盖「规则本身的测试」

**问题**：规则系统本身缺乏测试，关键元规则被错误修改后无法自动发现。

**建议**：作为 backlog 记录——未来为关键元规则编写**示例用例**（类似规则的 doctest），由 `check-rules.py` 做模式匹配验证（如检查是否仍包含「先读后写」关键词）。

**裁决状态**：⏳ 部分完成。当前仓库已提供 `scripts/harness/check-rules.py` 做结构、命名和引用粗筛；规则内容的 doctest-like / semantic regression 验证仍作为 backlog 跟踪。

---

## 第二部分 附录：盲点状态总览表

下表提供了 D1 8 条盲点的最终解决状态快速视图，可作为实施验证的 check-list。

| # | 盲点 | 状态 | 解决位置 / 说明 |
|---|------|------|----------------|
| 1 | **规则冲突的仲裁机制缺失** | **已完全解决** | `rules/review/01-rule-audit.md` 建立了审计*流程*，`rules/meta/00-rule-of-rules.md` / `AGENTS.md` 纳入了**仲裁条款**（当不同 AI 对规则冲突判断不一致时，以用户显式确认为准；若用户不在场，保守原则优先）。 |
| 2 | **Skill 工作流与场景规则的潜在竞合** | **已完全解决** | 采纳了**工具链中立原则**。`CLAUDE.md` 和 `AGENTS.md` 不嵌入 gstack 特定路由。场景规则描述结果，不描述步骤。 |
| 3 | **两仓模型下的路径感知容易失效** | **已通过规则侧与自动化共同缓解** | D1 提出的是**被动**"未知仓库停止原则"（当前目录既不是工具仓库也不是 `.polywiki/` 实例时停止）。当前已由 `rules/meta/02-safety.md`、`rules/meta/01-identity.md`、`rules/ops/00-wiki-instance-safety.md`、`AGENTS.md`、`CLAUDE.md` 与 `scripts/harness/run.py` / `check-impact.py` 的确定性 preflight 共同落地。 |
| 4 | **规则资产没有折旧/退役机制** | **已完全解决** | `meta/04-feedback.md` 包含 3 个月折旧规则：如果规则与当前架构明显不符且连续 3 个月未被触发，标记为 DEPRECATED，删除前寻求独立 AI 确认。 |
| 5 | **高风险触发条件是未经校准的经验值** | **部分解决** | 四级影响体系使用 D3 的阈值作为具体触发器，但它们被**显式标记为 v1 假设**。1 个月校准检查点已记录在 backlog 中。 |
| 6 | **AI CLI 的「自觉性」是单点故障** | **大部分解决** | Phase 7 的 Markdown 规则资产降低了对代理记忆的依赖；Phase 8 进一步交付了 `scripts/harness/check-commit.py`、`run.py` 和 `install-hooks.py`。剩余限制是 hooks 为 clone-local，新的 clone 仍需单独安装。 |
| 7 | **实例仓库内容的外部 API 泄漏风险被低估** | **部分解决** | `rules/ops/00-wiki-instance-safety.md` 和 `rules/ops/02-secrets-handling.md` 已覆盖实例安全、Level 1/2/3 读取边界与第三方外发禁令；Phase 8 又补上了 `check-commit.py` 的实例数据 / `.env` / 大文件阻断，但外部发送决策仍需规则与人工判断配合。 |
| 8 | **没有覆盖「规则本身的测试」** | **待办** | 当前已提供 `scripts/harness/check-rules.py` 的结构与引用粗筛，但 doctest、关键词存在性回归和 semantic regression 仍未覆盖，继续保留在 backlog。 |

---

## 第三部分：架构决策记录（ADR）

> 以下 ADR 解释了三份原始文档之间的关键冲突及合成裁决依据。

### ADR-1：为什么采用职能目录而非 `scenes/` 单文件？

**背景**：文档 C 采用 `rules/scenes/dev.md`、`rules/scenes/test.md` 等单文件场景规则；文档 B 将其演进为 `rules/dev/`、`rules/test/` 等职能目录。

**决策**：采用**职能目录**作为规则分类的主架构。

**理由**：
1. **可扩展性**：当 `dev` 场景的规则从 1 条增长到 10 条时，C 的单一 `dev.md` 会膨胀失控，而 B 的 `dev/` 目录天然支持水平扩展（`00-pre-action.md`、`01-code-quality.md`、`02-architecture.md`…）。
2. **资产化理念**："规则资产"是整个体系的核心设计哲学，目录结构更能体现"资产可累积"的特性。
3. **与脚本体系对应**：`run.py --pre dev` 可以直接映射到 `rules/dev/` 目录，加载逻辑更清晰。
4. **保留 Scene Mapping**：C 的"场景映射"概念仍然保留，只是物理路径从 `rules/scenes/<name>.md` 变为 `rules/<name>/*.md`。

**遗留处理**：
- `rules/scenes/lint.md` → 映射为 `rules/lint/00-lint-strategy.md`
- `rules/scenes/production.md` → 映射为 `rules/ops/00-wiki-instance-safety.md`
- `rules/phases/` → **保留**，与 `.planning/phases/` 保持命名映射

---

### ADR-2：为什么元规则采用 6 文件制？

**背景**：文档 B 定义了 3 个元规则（`00-rule-of-rules`、`01-impact-assessment`、`02-rule-lifecycle`）；文档 C 定义了 5 个元规则（`01-identity` ~ `05-determinism`）。文档 A 明确引用了 `rules/meta/02-safety.md` 和 `rules/meta/04-feedback.md`。

**决策**：采用**6 元规则框架**，以 C 的 5 个编号为基础，将 B 的 `01-impact-assessment` 顺延为 `05`。

**融合后的元规则框架**：

```
rules/meta/
├── 00-rule-of-rules.md       # 整合：B-00 的规则优先/冲突检测 + C-05 的确定性原则
├── 01-identity.md            # 直接来自 C-01
├── 02-safety.md              # 直接来自 C-02，并入 A 建议的"未知仓库停止原则"
├── 03-quality.md             # 直接来自 C-03
├── 04-feedback.md            # 整合：C-04 的反馈协议 + B-02 的规则生命周期 + A 的退役建议
└── 05-impact-assessment.md   # 来自 B-01 的影响范围分级（编号顺延）
```

**理由**：
1. **兼容 A 的引用**：若采用 B 的 3 元规则结构，A 对 `02-safety.md` 和 `04-feedback.md` 的全部引用建议将悬空，造成信息丢失。
2. **维度完整性**：C 的 5 个元规则覆盖了身份、安全、质量、反馈、确定性，维度更完整，与 AGENTS.md 的结构也更匹配。
3. **B 的核心内容得以保留**：`impact-assessment` 分级表是 B 的核心贡献，通过编号顺延的方式完整保留。

---

### ADR-3：为什么 `rule-check.py` 被扩展为 `scripts/harness/` 套件？

**背景**：文档 C 和 A 都提到单一的 `scripts/rule-check.py`；文档 B 设计了 `scripts/harness/` 多脚本套件（`check-commit.py`、`check-test.py`、`check-impact.py`、`check-rules.py`、`run.py`、`install-hooks.py`）。

**决策**：设计上采用 B 的**多脚本套件**架构，并在 Phase 8 交付 `check-impact.py`、`check-commit.py`、`check-test.py`、`check-rules.py`、`run.py`、`install-hooks.py`，同时保留原 `rule-check.py` 的设计精神。

**功能映射**：

| C 的 `rule-check.py` 职责 | B 的对应脚本 |
|---------------------------|--------------|
| 结构检查（目录存在性） | `check-rules.py` |
| 文件命名检查（`NN-name.md`） | `check-rules.py` |
| 引用检查（AGENTS.md/CLAUDE.md 中的路径） | `check-rules.py` |
| 语义层面的规则矛盾检测 | **明确不做** |
| 增加被动检查（A 建议的 pre-commit hook） | `check-commit.py` + `install-hooks.py` |
| 统一入口 | `run.py` |

**理由**：
1. **职责分离**：单一脚本在功能膨胀时会变得难以维护。多脚本设计将"数据收集"（`check-impact.py`）、"硬性约束"（`check-commit.py`）、"规则健康"（`check-rules.py`）和"统一入口"（`run.py`）清晰分离。
2. **工程可执行性**：`install-hooks.py` 预期提供可一键部署的 pre-commit hook，比"建议探索"更具行动力。
3. **边界清晰**：所有脚本都继承 C 的声明——"不是规则引擎"，只做确定性检查。

> 注：文档 B 中提及的 `scripts/git-hooks/pre-commit` 路径因与 `scripts/harness/` 套件的统一入口设计冲突，设计上改为统一使用 `scripts/harness/install-hooks.py` 作为 hook 安装入口；该实现已在 Phase 8 落地，并保持 clone-local。

---

### ADR-4：为什么保留 `phases/` 目录？

**背景**：文档 C 设计了 `rules/phases/` 与 `.planning/phases/` 的命名映射机制；文档 B 完全省略了这一层。

**决策**：**保留** `rules/phases/` 目录。

**理由**：
1. **GSD 工作流集成**：`.planning/phases/` 是项目当前的里程碑管理方式，`rules/phases/` 的映射关系可以让 AI 在执行特定阶段任务时自动加载对应的阶段规则，这与现有的 GSD 工作流无缝集成。
2. **零冲突成本**：`phases/` 与 B 的职能目录体系互不干扰，不会增加架构复杂度。
3. **未来扩展性**：随着项目从 v1.0 演进，按阶段定制规则会成为高频需求（如发布阶段的特殊检查规则）。

---

### ADR-5：关于"强制阻断脚本"的设计哲学冲突

**背景**：文档 C 的 Premise 2 明确声明："规则执行轻量：由 AI CLI 在行动前自检读取，**不依赖外部强制拦截脚本**。" 而文档 B 设计了 `check-commit.py` 的硬性约束（直接返回非零退出码）和 git pre-commit hook。文档 A 也建议增加"被动检查功能"来弥补 AI 自觉性的不足。

**决策**：**明确采用强制阻断机制**，修正 C 的 Premise 2；规则层在 Phase 7 落地，脚本 / hook 层在 Phase 8 落地。

**理由**：
1. **与盲点分析一致**：A 明确指出"AI CLI 的自觉性是单点故障"，如果不引入外部强制检查，整个 Harness 体系将失去失效保护。
2. **与 harness 哲学一致**："前馈控制"和"确定性代码化"要求将关键约束编码为不可绕过的检查。如果完全依赖 AI 自觉读取，这与传统的"请 AI 注意"没有本质区别。
3. **实际可执行性**：`check-commit.py` 计划通过 git hook 自动运行，不增加 AI 的认知负担，反而减少了 AI 需要"记住"的规则数量。

**修正后的表述**：
> 规则执行以 AI CLI 行动前自检读取为主，以 `scripts/harness/` 脚本和 git hook 等硬性约束为失效保护。当前仓库已具备 `run.py` 统一 preflight、`check-commit.py` 硬阻断和 `install-hooks.py` hook 安装路径；由于 hooks 是 clone-local，新的 clone 仍需单独安装。

---

## 第三部分 附录：冲突对照总览表

下表以结构化方式总结了 D2（`harness-rules-design.md`）与 D3（`root-master-design-20260417-145211.md`）之间的关键冲突及其在合并文档中的最终解决方案。这可以作为快速索引，帮助理解为什么某些设计选择被保留而另一些被舍弃。

| 冲突 | D2 立场 | D3 立场 | 解决方案 |
|------|---------|---------|---------|
| **目录范式** | 分类子目录（`dev/`、`test/`、`ops/`、`docs/`） | 场景文件（`scenes/dev.md`、`scenes/test.md`） | **D2 胜出**。选择分类子目录是为了可扩展性和无冲突增长。 |
| **脚本复杂度** | `scripts/harness/`（6 个脚本） | `scripts/rule-check.py`（1 个脚本） | **D2 胜出**，并已在 Phase 8 落地；边界仍是任何脚本都不是"规则引擎"。 |
| **ops/ vs production.md** | `rules/ops/` | `rules/scenes/production.md` | **`ops/` 胜出**。实例安全是跨领域关注，不是单个场景。 |
| **review/ 作为分类 vs meta feedback** | `rules/review/`（3 个文件） | Review 嵌入 `meta/04-feedback.md` | **两者并存**。`review/` 存放行动后和审计流程；`meta/04-feedback.md` 存放演进协议。 |
| **lint 作为场景 vs dev/** | 无 `lint/` 分类 | `rules/scenes/lint.md` | **合并入 `dev/`**。Lint/format 关注归入 `rules/dev/01-code-quality.md` 和 `rules/dev/03-cli-contract.md`。<br>*(注：在最终合并版 `2026-04-17-harness-rules-design-merged.md` 中，`lint/` 被保留为独立职能目录，以便更清晰地对应 lint 工作流。)* |
| **phases/ 存在性** | 未提及 | `rules/phases/` 映射到 `.planning/phases/` | **D3 胜出**。低开销，高未来价值。 |
| **影响评估模型** | 四级分级 | 二元高风险列表 | **融合**（见 ADR 及第一部分影响评估说明）。 |
| **规则退役** | `meta/02-rule-lifecycle.md` | 未提及 | **D2 胜出**。采纳 3 个月折旧规则。 |
| **Git hooks** | `install-hooks.py` + `check-commit.py` pre-commit | 未提及 | **D2 胜出**。Phase 8 已提供 hook 安装脚本和提交时硬护栏；hooks 保持 clone-local。 |
| **gstack 耦合** | 未提及 | `CLAUDE.md` 中嵌入 Skill Routing | **排除**。遵循工具链中立原则（见第一部分盲点 #2）。 |
| **codex review vs `check-rules.py`** | `check-rules.py` 做粗筛 | `codex review rules/meta/` 做语义检查 | **两者并用**。未来 `check-rules.py` 只做快速确定性初筛；`codex review` 是可选的深度二筛。 |
| **`rules/CHECKLIST.md` vs `README.md`** | `CHECKLIST.md` 作为工作流映射 | `README.md` 作为目录索引 | **两者并存**。`README.md` 是目录索引；`CHECKLIST.md` 是工作流映射。它们服务不同读者。 |
| **Meta 文件内容** | `00-rule-of-rules`、`01-impact`、`02-lifecycle` | `01-identity`、`02-safety`、`03-quality`、`04-feedback`、`05-determinism` | **融合为 6 文件 canonical 结构**：`rules/meta/00-rule-of-rules.md` 到 `rules/meta/05-impact-assessment.md`，以更紧凑的方式保留全部维度。 |
| **E2E 规则深度** | `rules/test/01-e2e-rules.md` + `02-production-data-e2e.md` | 统一的 `scenes/test.md` | **D2 胜出**。E2E 和真实数据关注足够不同，值得单独文件。 |
| **docs/ 迁移** | legacy `docs/polywiki-design/` → `docs/design/` | 未提及 | **D2 胜出**。规范路径现已收敛到 `docs/design/`，并由 `docs/README.md` 提供统一入口；后续新增引用应继续使用该 canonical 路径。 |

---

## 第四部分：Approach 选择 rationale

> 原始来源：`root-master-design-20260417-145211.md` 的 "Approaches Considered" 和 "Recommended Approach"。

### 考虑过的方案

#### Approach A: Minimal Viable
快速生成一个简洁的 CLAUDE.md，更新 AGENTS.md，rules/ 只放 4 个核心文件（meta.md、dev.md、test.md、commit.md）。无自动化脚本，完全依赖 agent 自觉读取。
- **Effort**: S
- **Risk**: Low
- **Pros**: 快速落地，不增加维护负担
- **Cons**: 规则混放，无自动化校验，场景扩展后容易混乱

#### Approach B: Ideal Architecture (Recommended)
完整的项目上下文 + 代理合约 + 分门别类的规则目录（meta/、scenes/、phases/）。规划增加 `scripts/rule-check.py` 做确定性校验（文件名规范、目录结构、死链检测）。AGENTS.md 升级为正式的行为合约，明确规则加载协议和反馈机制。
- **Effort**: M-L
- **Risk**: Low-Med
- **Pros**: 结构清晰，可扩展，自动化校验减轻认知负担
- **Cons**: 需要一次性投入 4-6 小时

#### Approach C: "Deterministic First"
在 B 的基础上，规则文件采用结构化格式（YAML frontmatter + markdown），scripts/harness.py 作为轻量级规则引擎。自动化检查覆盖更广，甚至能检测元规则之间的关键词冲突。
- **Effort**: L
- **Risk**: Med
- **Pros**: 自动化程度最高，最符合补充原则
- **Cons**: 规则引擎本身成为需要维护的代码，可能过度设计

### 最终选择：Approach B 的演进版

**选择 Approach B：理想架构方案。**

理由：C 方案的规则引擎虽然诱人，但在当前阶段可能属于「为未来预留的复杂性」，违反了 YAGNI 原则。B 方案在「足够自动化」和「不过度设计」之间取得了最佳平衡。

**关键边界说明**：未来的 `scripts/harness/check-rules.py` 也不应成为「规则引擎」。它应保持无状态、无解析器、不处理 YAML frontmatter，只做目录存在性、文件名格式、死链等最基础的确定性检查。这正是 B 与 C 的分界线：C 会写一个需要维护的引擎，B 只写一个一次性验证脚本。

**当前演进**：截至 2026-04-18，Phase 7 已完成 Markdown rule assets、`rules/phases/` 映射和 `rules/meta/05-impact-assessment.md` 的 canonical 收敛；Phase 8 已完成 `scripts/harness/` 多脚本套件交付，并把规则 doctest / semantic regression 继续保留在 backlog。

---

## 第五部分：Open Questions、待验证假设与待办事项

### Open Questions

1. **e2eTest/ 与 tests/ 的权重**：测试场景规则中，是否需要明确 e2eTest/ 的优先级高于 tests/，特别是在涉及核心工作流变更时？
2. **规则数量膨胀索引机制**：随着项目演进，职能规则目录下的文件可能从 3-4 个增长到 10+ 个。是否需要引入「规则索引」机制（如 `rules/CHECKLIST.md` 的自动更新），还是保持手动维护？

### v1 假设（待验证）

以下阈值和条件被标记为 **v1 假设**，需要在实际运行 1 个月后根据触发频率和漏检情况进行校准：

| 假设项 | 当前值 | 验证指标 |
|--------|--------|----------|
| 高风险文件修改数阈值 | > 3 个文件 | 实际触发频率是否过高/过低 |
| 高风险代码删除行数阈值 | > 10 行 | 是否有漏检的大删改 |
| 规则退役周期 | 3 个月未触发 | 是否太短或太长 |
| 核心模块清单 | `cli.py`、`ingest/` | 是否需要扩展 |
| 跨模块上浮规则 | 涉及 2+ 子包自动上浮一级 | 是否导致过度审查 |

### Backlog（未来增强）

1. **规则语义测试 / doctest（盲点 #8）**
   - 未来：添加关键词存在性检查（例如验证 `meta/02-safety.md` 仍包含"先读后写"短语）、doctest-like 示例，以及 semantic regression 测试。
   - 候选实现：扩展 `check-rules.py` 增加轻量"doctest"模式，或创建新的 `check-rule-doctest.py`。

2. **`docs/README.md` 统一入口与 `docs/design/` 收敛后的后续维护**
   - 路径迁移已执行完成；后续需要继续把新文档、`CLAUDE.md`、`AGENTS.md` 和未来 `rules/docs/` 规则中的 legacy 引用替换为 `docs/design/`。

3. **潜在的 YAML frontmatter 探索**
   - 如果规则集增长到 ~30 个文件以上，评估轻量 YAML frontmatter（title、version、deprecated-since、related-rules）是否能改善 `check-rules.py` 并实现自动生成索引。
   - **约束**：任何 frontmatter 添加必须保持在"规则引擎"阈值之下（即只做元数据，不做解释逻辑）。

4. **盲点 #7 的 Level 1/2/3 数据敏感度分级**
   - 如果项目开始处理真正的敏感实例数据（PII、实例仓库中的 API key），重新审视 D1 的三级分级并将其嵌入 `ops/00-wiki-instance-safety.md`。

5. **规则索引自动化**：探索由脚本自动生成 `rules/CHECKLIST.md` 索引的可能性。
6. **e2eTest 权重评估**：在核心工作流变更时，明确 e2eTest/ 与 tests/ 的执行优先级。

---

## 第六部分：已知限制

1. **代理自我声明仍是主要执行通道之一**
   - 当前仓库已具备 `scripts/harness/` 级别的确定性 preflight、提交硬护栏和 hook 安装器，但如果维护者没有在当前 clone 安装 hooks，仍然需要代理主动运行 `python scripts/harness/run.py --pre <workflow>`。

2. **规则冲突检测是粗粒度的**
   - 当前只能依赖人工 / AI 审查和文本一致性检查；未来的 `check-rules.py` 也只应扫描语法模式（如 MUST/NEVER 碰撞），而不是成为语义引擎。深层一致性检查仍需要独立 AI 审查（`codex review` 或等效方式）。

3. **"v1 假设"阈值需要经验校准**
   - Large/Critical 触发器（>3 文件、>10 行删除、核心模块列表）是合理猜测，不是数据驱动的。在校准前可能产生误报（过多审查开销）或漏报（遗漏风险）。

4. **Git hooks 是 clone-local 的**
   - `install-hooks.py` 写入 `.git/hooks/` 的行为不会跨 clone 共享。新的 clone 仍需要单独安装 hook；这是 Git 的已知限制，不是设计疏忽。

5. **工具链中立降低了便利性**
   - 排除 gstack Skill Routing 后，代理失去了常见工作流的"一句话指令"。代价是可移植性，但对于长期停留在 gstack 的用户可能增加摩擦。

---

## 第七部分：与来源文档的差异与事实勘误

### 取自 D2（OpenHarness 设计）的内容

- **目录结构**：`rules/dev/`、`test/`、`commit/`、`review/`、`ops/`、`docs/`、`rules/phases/`；已交付的 `scripts/harness/` 套件；`docs/README.md` 统一入口和 `docs/design/` 规范根目录。
- **脚本哲学**："脚本不做智力判断，只做数据收集和硬性约束校验。"
- **四级影响评估**（Small/Medium/Large/Critical）和跨模块自动上浮规则。
- **Git hook 安装**（`install-hooks.py`）和 `--skip` 机制及日志；其中 hooks 仍保持 clone-local，需要每个 clone 单独安装。
- **`rules/CHECKLIST.md`** 作为工作流映射。
- **`--json` 协议稳定性** 作为核心不变量，有专门的 `rules/dev/03-cli-contract.md`。
- **E2E 规则深度**：E2E 规则和真实数据 dogfooding 分开存放。

### 取自 D3（office-hours 设计）的内容

- **5 个 meta 文件**（`01-identity.md` 到 `05-determinism.md`）作为元规则基础层。
- **`rules/phases/`** 与 `.planning/phases/` 的集成。
- **具体 v1 阈值**（>3 文件、>10 行删除、核心模块、实例/Git）作为触发器。
- **`rules/README.md`** 作为目录索引。
- **AGENTS.md 作为正式代理契约**，包含显式的规则加载协议和反馈协议。
- **拒绝完整规则引擎** — 作为 `scripts/harness/` 套件的硬性边界。

### 合成过程中合并或创建的内容

- **影响评估融合**：D2 的分级 + D3 的阈值 = 统一的 4 级 + 触发器表。
- **Meta 内容整合**：D2 的 rule-of-rules、impact-assessment、rule-lifecycle 已被收敛进 canonical 6 文件结构（`rules/meta/00-rule-of-rules.md` 到 `rules/meta/05-impact-assessment.md`）；其中影响评估的最终路径是 `rules/meta/05-impact-assessment.md`。
- **`review/` + `meta/04-feedback.md` 并存**：审查流程在 `review/` 中；反馈/演进协议在 `meta/` 中。
- **工具链中立原则**：源自 D1 修订后的盲点 #2，作为 D3 Skill Routing 的显式排除。

### D3 的事实性错误：`scripts/` 并非"新建"

D3 声称："`scripts/` 目录在此次设计中新建"和"新建 `scripts/` 目录，编写 `scripts/rule-check.py`"。这是**事实性错误**。设计时仓库已经包含 `scripts/demo.sh`（D2 §2.1 中列出）。`scripts/` 目录是**扩展**而非创建。

### D3 的遗漏：`--json` 协议稳定性

D3 的设计完全没有提到 `--json`、CLI 契约或协议稳定性。D2 将其提升为**四大核心不变量之一**，并创建了专门的规则文件（`rules/dev/03-cli-contract.md`）。由于 JSON API 的向后兼容性对 poly-llm-wiki 的 CLI 契约至关重要，D2 的立场被原样采纳。

---

## 第八部分：文档集阅读指南

| 文档 | 角色 |
|------|------|
| `docs/superpowers/specs/2026-04-17-harness-rules-design-merged.md` | **权威合并设计** — 目录结构、脚本规范、规则文件清单、实施计划 |
| `docs/RULES-BLINDSPOTS-and-rationale.md`（本文档） | **依据与待办** — 设计为何如此，还有哪些待解决，冲突裁决与 ADR |
| `CLAUDE.md` | **项目上下文 + harness 使用手册** — 代理如何加载规则和调用脚本 |
| `AGENTS.md` | **代理行为契约** — 规则加载协议、反馈协议、安全护栏 |
| `rules/meta/*.md` | **基础** — 身份、安全、质量、反馈、确定性、影响评估 |
| `rules/{dev,test,commit,review,ops,docs,lint}/*.md` | **职能规则** — 领域特定指令 |
| `rules/phases/*.md` | **里程碑对齐规则** — 处理特定规划阶段时加载 |

---

## 附录：设计价值观观察

> 原始来源：`root-master-design-20260417-145211.md` 末尾的 "What I noticed about how you think"。

- 你把「规则」看得比「产出物」更重。你说："产出物是一次性的，规则才是永久资产。" 这直接决定了整个设计的优先级——我们不只是在写几个 markdown 文件，而是在建立一个能自我进化的系统。
- 你对 harness 的理解层次很深：前馈控制、反馈机制、独立 review、影响范围评估。这不是表面上的流程意识，而是工程方法论的内化。
- 最让我印象深刻的是你补充的原则："所有确定性的、不需要智力判断的环节，用代码实现。只有需要智力判断的环节，才调用大模型。" 这个边界划得非常清晰，它避免了两种极端：完全依赖 AI 的自觉性，或者过度工程化地写规则引擎。

---

## 附录：修订记录

- 2026-04-17 初版（`RULES-BLINDSPOTS.md`）
- 2026-04-17 修正第 2 条：将「gstack Skill 优先」改为「工具链中立原则」，避免对 gstack 的过度耦合
- 2026-04-17 合并为三文档统一版，增加 ADR 和 rationale 章节
- 2026-04-17 二次合并：从 `harness-rules-design.md` 和 `harness-rules-supplement.md` 补充了详细触发条件、冲突对照表、盲点状态总览、待办事项、已知限制、文档集阅读指南及事实勘误
