# PolyWiki

> **MVP 快速上手版** | 完整架构设计见 [`README.original.md`](./README.original.md)

**一句话：PolyWiki 是一个终端 CLI 工具，让你用 Karpathy 的 LLM Wiki 模式管理个人知识库。**

人类做**主编**，LLM 做**程序员**，终端是**编译器**，VSCode 是 **IDE**。

---

## 这解决什么问题？

如果你符合以下任意场景，PolyWiki 可能就是为你设计的：

| 场景 | 痛点 | PolyWiki 的做法 |
|---|---|---|
| **工作资料堆积** | 会议纪要、竞品 PDF、聊天记录散落在下载文件夹，找的时候全靠记忆 | 拖进 `raw/`，CLI 自动编译成带链接的 wiki 页面 |
| **笔记整理疲劳** | 用 Notion/Obsidian 时，整理笔记的时间比读资料还长 | LLM 自动分类、提取实体、建立双向链接 |
| **查询没有上下文** | 直接问 ChatGPT，它不知道你的项目背景，答案泛泛而谈 | 基于你已经整理好的 wiki 作答，答案带引用和来源 |

---

## 核心比喻

> **人类是主编，LLM 是程序员，终端是编译器，VSCode 是 IDE。**

你的工作是**扔资料**和**提问题**。LLM 的工作是**总结、链接、归档**。你不需要手动维护目录结构，也不需要逐条写标签。

---

## 5 分钟快速开始

### 1. 安装

```bash
# 方式一：pip
pip install polywiki

# 方式二：npm
npm install -g polywiki
```

> MVP 阶段采用 Python (Typer) 实现，支持 macOS / Linux / WSL。Windows 原生支持在 Roadmap 中。

### 2. 初始化仓库

```bash
pw init ~/polywiki
cd ~/polywiki
```

这会创建一个 Git 仓库，并生成 `.polywiki/config.toml` 和 VSCode 工作区配置。

### 3. 配置 LLM

编辑 `~/.polywiki/config.toml`：

```toml
[llm]
provider = "openai"      # 或 "anthropic" / "ollama"
model = "gpt-4o-mini"
api_key = "sk-..."
```

### 4. 创建第一个项目

```bash
pw project create work-saas
```

### 5. 扔一份资料，让 LLM 编译

```bash
# 把任意 markdown / pdf / txt 拖进 raw/
cp ~/Downloads/competitor_report.pdf ~/polywiki/projects/work-saas/raw/

# 编译
pw ingest work-saas
```

LLM 会自动：
- 读取 `raw/` 里的新文件
- 在 `wiki/` 生成/更新相关页面
- 更新 `wiki/index.md` 和 `wiki/log.md`
- 建立页面间的双向链接

### 6. 提问

```bash
pw query work-saas "竞争对手最近的定价策略有什么变化？"
```

答案会引用具体的 wiki 页面（如 `[[decision_pricing]]`），并自动把高质量问答存回 `wiki/`。

### 7. 可视化浏览

```bash
pw open work-saas
```

自动用 VSCode 打开 `projects/work-saas/wiki/index.md`，配合 [Foam](https://foambubble.github.io/foam/) 插件查看知识图谱。

---

## 产品形态：极简目录

```text
┌─────────────────────────────────────────────────────────┐
│  ~/polywiki/           ← 根目录（一个 Git 仓库）         │
├─────────────────────────────────────────────────────────┤
│  .polywiki/                                             │
│  └── config.toml         API Key、默认模型              │
│                                                         │
│  projects/                 📁 项目隔离区                 │
│  └── work-saas/                                         │
│      ├── raw/              原始资料（人类只写）          │
│      ├── wiki/             LLM 维护的知识网络            │
│      │   ├── index.md      项目目录                     │
│      │   ├── log.md        更新日志                     │
│      │   └── ...           自动生成的页面                │
│      └── schema/                                        │
│          └── AGENTS.md     告诉 LLM 怎么整理笔记        │
└─────────────────────────────────────────────────────────┘
```

**关键约定**：
- `raw/` = 人类扔资料的地方，LLM 只读
- `wiki/` = LLM 自动写的地方，人类浏览 + 轻编辑
- `schema/AGENTS.md` = 项目的"整理规则说明书"

---

## 安装后的第一周：小明的故事

### Day 1：收到第一份资料

早上收到一份竞品 PDF，直接拖到 `projects/work-saas/raw/`：

```bash
$ pw ingest work-saas
```

> LLM 读完新文件，自动在 `wiki/` 生成 `entity_competitor_x.md`，并把它链接到 `decision_pricing.md`。

### Day 3：开会前快速提问

下午有个定价策略讨论会，先问一句：

```bash
$ pw query work-saas "竞争对手最近的定价策略有什么变化？"
```

> 答案引用 `[[decision_pricing]]`，并标注来源 `raw/competitor_report_2026.pdf`。问答自动存回 `wiki/qa_pricing_20260413.md`。

### Day 7：查看知识结构

周末想梳理一下这周积累了什么：

```bash
$ pw open work-saas
```

> VSCode 打开 `wiki/index.md`，Foam 图谱展示所有页面和链接关系。

---

## CLI 命令速查

| 命令 | 作用 | MVP 可用？ |
|---|---|---|
| `pw init <path>` | 初始化 PolyWiki 仓库 | ✅ |
| `pw project create <name>` | 创建新项目 | ✅ |
| `pw ingest <project>` | 编译 `raw/` → `wiki/` | ✅ |
| `pw query <project> "<question>"` | 基于 `wiki/` 查询 | ✅ |
| `pw open <project>` | 用 VSCode 打开 wiki 入口 | ✅ |
| `pw lint <project>` | 检查矛盾、孤立页、断链 | ⏳ Phase 2 |
| `pw query-global "..."` | 跨项目查询 | ⏳ Phase 3 |

---

## VSCode 集成

PolyWiki **不开发新编辑器**。它生成标准 Markdown + 标准 Wikilink，直接复用 VSCode 的 [Foam](https://foambubble.github.io/foam/) 插件。

**为什么用 VSCode + Foam，而不是 Obsidian？**

1. **开发者已经在 VSCode 里** — 不用切换应用，知识库和代码在同一个窗口
2. **零迁移成本** — 纯 Markdown + Git，没有任何专有格式锁定
3. **Foam 足够好** — 图谱渲染、反向链接、标签搜索都能满足需求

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

需要手动安装的插件：
- [Foam](https://marketplace.visualstudio.com/items?itemName=foam.foam-vscode)
- [Markdown All in One](https://marketplace.visualstudio.com/items?itemName=yzhang.markdown-all-in-one)

---

## MVP 边界说明

当前版本是 **Phase 1（单项目跑通）**。它能做的：

- ✅ 初始化仓库和项目
- ✅ 自动将 `raw/` 资料编译为 `wiki/` 页面
- ✅ 基于 `wiki/` 进行带引用的问答
- ✅ 用 VSCode + Foam 可视化浏览

**现在还不能做的**（会在后续版本支持）：

- ⏸ 跨项目引用和全局查询
- ⏸ 自动矛盾检测和断链检查
- ⏸ `schema-shared/` 共享规则继承
- ⏸ Token 预算和 L0-L3 层级索引优化

如果你现在只需要**一个项目**的知识管理，MVP 已经够用。

---

## Roadmap

### Phase 1：单项目跑通（当前 / MVP）
- [x] `pw init` / `pw project create`
- [x] `pw ingest <project>`
- [x] `pw query <project>`
- [x] 自动生成 `wiki/index.md` + `wiki/log.md`
- [x] VSCode 配置模板

**目标**：一个周末能跑通，证明"编译型知识架构"在单个项目内有效。

### Phase 2：质量与规模
- [ ] `pw lint <project>`（矛盾/孤立页/断链检测）
- [ ] Token 预算管理（L0-L3 层级索引）
- [ ] 本地 sqlite-vec 混合搜索增强

**目标**：wiki 增长到 50+ 页面时依然好用。

### Phase 3：多项目协同
- [ ] `schema-shared/` 基础规则继承
- [ ] `[[project::page]]` 跨项目链接
- [ ] `_meta/` 全局索引自动生成
- [ ] `pw query-global` 跨项目查询

**目标**：多个项目之间的知识能受控地产生复利。

---

## 设计信条

1. **人类做主编，LLM 做程序员** —— 人类负责扔资料、提问题、做裁决；LLM 负责总结、链接、检查。
2. **终端是编译器，VSCode 是 IDE** —— CLI 负责编译动作，Foam 负责可视化浏览。
3. **物理隔离** —— 每个项目的 `raw/` 和 `wiki/` 物理分开，避免信息污染。
4. **渐进复杂** —— MVP 只跑通单项目，多项目能力是后续自然演进。

---

## 相关资源

- 理论基础：[Karpathy's LLM Wiki Gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)
- 完整架构设计：[README.original.md](./README.original.md)
