# PolyWiki (Redesign)

> **精简 MVP 版** | 完整架构与 Schema 系统设计见 [`ARCHITECTURE.redesign.md`](./ARCHITECTURE.redesign.md)

**一句话：PolyWiki 是一个终端 CLI 工具，让你在 5 分钟内把任何资料变成可验证、可查询的结构化知识。**

人类做**主编**（拥有最终编辑权），LLM 做**程序员**（只写草稿），终端是**编译器**（生成 preview 等待确认），VSCode 是 **IDE**。

---

## 为什么重新设计？

原 MVP 的核心假设是"自动整理笔记"，但这解决的是一个**浅层痒点**——Notion AI、Obsidian 插件都能做。

真正让用户不敢用、用几次就放弃的，是**"我不敢相信 AI 整理出来的东西"**。

所以这个 redesign 的 MVP 把**"可验证"**作为默认机制：
- LLM 不直接写 `wiki/`，而是生成 **preview/diff**
- 人类主编**逐条确认**后才定稿
- 每次 ingest 后自动生成 **query test**，立刻验证效果

---

## 这解决什么问题？

| 场景 | 核心恐惧 | PolyWiki 的做法 |
|---|---|---|
| **工作资料堆积** | 竞品报告、会议纪要散落在下载文件夹，找的时候全靠记忆 | `pw triage` 扫描推荐 → `pw ingest` 生成 preview → 确认后写入带链接的 wiki |
| **不敢让 AI 自动整理** | 不知道 AI 总结得对不对，怕误导决策 | **Preview-Confirm 机制**：每份资料的提取结果都让你先过目 |
| **查询没有上下文** | 直接问 ChatGPT，它不知道你的项目背景 | 基于你已确认过的 wiki 作答，答案带精确引用 `[[page]]` |
| **不知道该 ingest 什么** | 文件太多，不知道哪些值得进知识库 | `pw triage` 自动排序，告诉你"高优先级 ingest"和"建议跳过" |
| **不知道怎么定义规则** | 写 schema 像写 prompt 工程，门槛太高 | **引导式 wizard**：回答 3 个问题，系统自动生成你的专属 schema |

---

## 核心信条

> **人类做主编 = 人类拥有最终编辑权。LLM 只写草稿，人类一键定稿。**

你的工作是：
1. **扔资料**（或让 `triage` 帮你筛选）
2. **确认 preview**
3. **提问题**

LLM 的工作是：
1. 分类、提取、建链接
2. 生成 preview 等待你批准
3. 基于已批准的 wiki 作答

---

## 5 分钟快速开始

### 1. 安装

```bash
pip install polywiki
```

### 2. 初始化仓库

```bash
pw init ~/polywiki
cd ~/polywiki
```

### 3. 配置 LLM

编辑 `~/.polywiki/config.toml`：

```toml
[llm]
provider = "openai"
model = "gpt-4o-mini"
api_key = "sk-..."
```

### 4. 创建第一个项目（引导式 Wizard）

```bash
pw project create work-saas
```

你会被问到：
- 你的项目主要处理什么类型的资料？
- 你最关心提取什么信息？
- 有没有特殊格式要求？

系统会根据你的回答，自动生成 `schema/AGENTS.md` 和初始模板。

### 5. 筛选资料

```bash
pw triage work-saas ~/Downloads/
```

输出示例：

```
扫描完成，发现 12 个新文件：

[高优先级]
📄 competitor_report_v2.pdf → 竞品分析 (置信度 92%)
📄 meeting_20260413.md → 会议纪要 (置信度 98%)

[低优先级/跳过]
🚫 receipt_2026.pdf → 非项目相关文档
🚫 screenshot_001.png → 无法提取文本
```

### 6. 扔一份资料，生成 Preview

```bash
cp ~/Downloads/competitor_report_v2.pdf ~/polywiki/projects/work-saas/raw/
pw ingest work-saas
```

你会看到类似这样的 preview：

```
═══ Ingest Preview for work-saas ═══
Source: raw/competitor_report_v2.pdf
Template: competitor (confidence: 92%)

┌─ 新页面 (2) ─────────────────────────┐
│ 1. entity_competitor_x.md            │
│    🏢 竞争对手 X 分析                │
│ 2. decision_20260413_pricing.md      │
│    ✅ 定价策略相关决策               │
└──────────────────────────────────────┘

┌─ 更新页面 (1) ───────────────────────┐
│ 3. topic_pricing_strategy.md         │
│    + 新增链接到 decision_20260413... │
└──────────────────────────────────────┘

┌─ 检测到的实体 ───────────────────────┐
│ 🏢 entity_competitor_x      (新)     │
│ 💰 topic_pricing_strategy   (更新)   │
│ ✅ decision_20260413_pricing (新)    │
└──────────────────────────────────────┘

[Y] 全部确认  [e] 编辑实体  [s] 跳过页面  [n] 取消
```

按 `Y` 确认后，才真正写入 `wiki/`。

### 7. 提问验证

```bash
pw query work-saas "竞争对手最近的定价策略有什么变化？"
```

答案会引用具体的 wiki 页面（如 `[[decision_20260413_pricing]]`），并自动把高质量问答存回 `wiki/`。

### 8. 检查单页质量

```bash
pw inspect work-saas wiki/decision_20260413_pricing.md
```

输出：

```
页面质量评分: 89/100

✅ 来源清晰: 精确引用到 raw/competitor_report_v2.pdf
✅ 链接丰富: 4 个出站链接, 2 个入站链接
⚠️  时间模糊: "Q3" 未标注具体起止日期
```

### 9. 可视化浏览

```bash
pw open work-saas
```

自动用 VSCode 打开 `projects/work-saas/wiki/index.md`，配合 Foam 插件查看知识图谱。

---

## 产品形态：极简目录

```text
┌─────────────────────────────────────────────────────────┐
│  ~/polywiki/           ← 根目录（一个 Git 仓库）         │
├─────────────────────────────────────────────────────────┤
│  .polywiki/                                             │
│  ├── config.toml         API Key、默认模型              │
│  └── meta-templates/     系统内置的 4 个元模板          │
│                                                         │
│  projects/                 📁 项目隔离区                 │
│  └── work-saas/                                         │
│      ├── raw/              原始资料（人类只写）          │
│      ├── wiki/             经人类确认的知识网络          │
│      │   ├── index.md      项目目录                     │
│      │   ├── log.md        更新日志                     │
│      │   └── ...           确认后生成的页面              │
│      └── schema/                                        │
│          ├── AGENTS.md     项目规则（wizard 生成）      │
│          └── templates/    项目专属模板                  │
└─────────────────────────────────────────────────────────┘
```

**关键约定**：
- `raw/` = 人类扔资料的地方，LLM 只读
- `wiki/` = **经人类确认后**才写入，永远是"已审核"状态
- `schema/` = 项目的"整理规则说明书"，通过 wizard 生成，可渐进演化

---

## 内置的 4 个元模板

PolyWiki 不提供一堆具体场景模板，而是提供 **4 个底层元模板**，通过 wizard 组合成你的专属规则：

| 元模板 | 适用资料 | 提取模式 |
|---|---|---|
| `narrative` | 文章、报告、论文 | 主题 + 论点 + 证据 |
| `entity-profile` | 人物、公司、产品分析 | 实体 + 属性 + 关系 |
| `decision-log` | 会议纪要、决策记录 | 决策 + 行动项 + 风险 |
| `default` | 无法分类的文件 | 摘要 + 关键词 |

具体模板的创建和演化见 [`ARCHITECTURE.redesign.md`](./ARCHITECTURE.redesign.md)。

---

## CLI 命令速查

| 命令 | 作用 | MVP 可用？ |
|---|---|---|
| `pw init <path>` | 初始化 PolyWiki 仓库 | ✅ |
| `pw project create <name>` | 引导式创建项目 | ✅ |
| `pw triage <project> <path>` | 扫描并推荐 ingest 优先级 | ✅ |
| `pw classify <file>` | 判断文件类型和推荐模板 | ✅ |
| `pw ingest <project>` | 生成 preview，确认后写入 wiki | ✅ |
| `pw query <project> "<question>"` | 基于 wiki 查询 | ✅ |
| `pw inspect <project> <page>` | 单页面质量评分 | ✅ |
| `pw open <project>` | 用 VSCode 打开 wiki 入口 | ✅ |
| `pw lint <project>` | 矛盾/孤立页/断链检测 | ⏳ Phase 2 |
| `pw stats <project>` | 知识库统计可视化 | ⏳ Phase 2 |
| `pw verify <project>` | 理解验证（手写摘要测试） | ⏳ Phase 2 |
| `pw query-global "..."` | 跨项目查询 | ⏳ Phase 3 |

---

## VSCode 集成

PolyWiki **不开发新编辑器**。它生成标准 Markdown + 标准 Wikilink，直接复用 VSCode 的 Foam 插件。

**为什么用 VSCode + Foam？**
1. 开发者已经在 VSCode 里
2. 纯 Markdown + Git，零锁定
3. Foam 的图谱渲染足够好

初始化时自动生成的 `.vscode/settings.json`：

```json
{
  "foam.files.include": [
    "projects/**/wiki/**/*.md"
  ],
  "foam.files.exclude": [
    "**/raw/**",
    "**/.git/**"
  ]
}
```

---

## MVP 边界说明

当前版本是 **Phase 1（可信编译跑通）**。它能做的：
- ✅ 引导式生成项目 schema
- ✅ 自动筛选和分类资料
- ✅ 生成 preview，人类确认后写入 wiki
- ✅ 单页面质量检查
- ✅ 带引用的查询和验证

**现在还不能做的**：
- ⏸ 跨项目引用和全局查询
- ⏸ `pw lint` 自动矛盾检测
- ⏸ `pw stats` 知识库统计
- ⏸ `pw verify` 理解验证
- ⏸ L0-L3 层级索引的自动管理

如果你现在只需要**一个项目**的可信知识管理，MVP 已经够用。

---

## Roadmap

### Phase 1：可信编译跑通（当前 / MVP）
目标：**一个周末能跑通，证明"人类确认后的编译型知识架构"在单个项目内有效。**

- [x] `pw init` / `pw project create`（引导式 wizard）
- [x] `pw triage` / `pw classify`
- [x] `pw ingest <project>`（preview-confirm 机制）
- [x] `pw query <project>`（带引用）
- [x] `pw inspect <project> <page>`
- [x] 自动生成 `wiki/index.md` + `wiki/log.md`
- [x] 4 个元模板 + wizard 组合生成

### Phase 2：质量控制与习惯养成
目标：**wiki 增长到 30+ 页面时依然可信、可用，并让用户形成维护习惯。**

- [ ] `pw lint <project>`（矛盾/孤立页/断链检测）
- [ ] `pw stats <project>`（页面增长、链接密度、主题活跃度）
- [ ] `pw verify <project>`（手写摘要验证，对抗"整理了≠理解了"）
- [ ] Token 预算管理（L0-L3 层级索引自动启用）
- [ ] sqlite-vec 混合搜索增强

### Phase 3：多项目协同与网络锁定
目标：**多个项目之间的知识产生网络效应和迁移成本。**

- [ ] `schema-shared/` 基础规则继承
- [ ] `[[project::page]]` 跨项目链接
- [ ] `_meta/` 全局索引自动生成
- [ ] `pw query-global` 跨项目查询
- [ ] 共享概念自动上浮
- [ ] 项目级 whitelist 权限控制

---

## 与原版本的对比

| 维度 | 原版 README.md | Redesign 版 |
|---|---|---|
| 核心卖点 | "自动整理笔记" | **"可验证的编译型知识"** |
| `ingest` 行为 | LLM 直接写 wiki | **先生成 preview，人类确认后才写入** |
| schema 定义 | 用户自己写 AGENTS.md | **引导式 wizard，3 个问题自动生成** |
| 模板设计 | 具体场景模板（meeting, competitor...） | **4 个元模板，由 wizard 组合定制** |
| 质量验证 | 无（lint 在 Phase 2） | **preview + inspect + query test 三层验证** |
| 用户信任链 | 弱（自动=不敢信） | **强（每步都可验证）** |

---

*设计来源：基于 LLM-wiki 范式和 onboarding 心理学重新设计*
