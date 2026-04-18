<!-- generated-by: gsd-doc-writer -->

# PolyWiki AI Agent 使用指南

> 本文档面向使用 Claude Code CLI 等 AI 工具帮助用户管理 PolyWiki 实例的 AI Agent。
> 文档结构：第 1-4 节为 **Agent 初始化剧本**（新增，可执行决策树），第 5-12 节为现有操作参考。

---

## 1. Agent 初始化剧本（核心章节）

当用户说"创建 wiki"、"初始化知识库"、"新建笔记项目"时，Agent 必须按以下决策树执行。不要跳过任何检查步骤。

### 1.1 前置检查：CLI 安装

AI Agent 在帮助用户创建 wiki 之前，必须先检查 polywiki CLI 是否可用：

```
检查 polywiki --version 或 which polywiki
  ├── 不存在 → 进入安装流程
  │     ├── 【自动】检查 Python >= 3.12：python --version
  │     ├── 【自动】从工具仓安装：python -m pip install -e .
  │     └── 【自动】验证：polywiki --help 正常输出
  └── 存在 → 继续
```

**安装流程代码（Agent 可执行）：**

```bash
# 1. 检查 Python 版本（要求 >= 3.12）
python --version

# 2. 在 poly-llm-wiki 工具仓根目录执行安装
cd /path/to/poly-llm-wiki
python -m pip install -e .

# 3. 验证安装
polywiki --help
```

### 1.2 初始化决策树（自动 + 询问混合）

```
用户说"创建 wiki / 初始化 / 新建知识库"
    │
    ├──→ 【自动】检查当前目录类型
    │       ├──→ 存在 src/polywiki/、pyproject.toml、rules/ 等工具仓特征
    │       │       → 【询问】"当前在 poly-llm-wiki 工具仓，wiki 实例应创建到哪个目录？"
    │       │       → 用户指定目录后 cd 到该目录继续
    │       ├──→ 已存在 .polywiki/ 或 wiki/ 或 AGENTS.md
    │       │       → 【询问】"检测到已有 PolyWiki 实例，是否覆盖？（这会删除现有数据）"
    │       │       → 用户确认覆盖 → 继续
    │       │       → 用户拒绝 → 询问新的实例名称或目录
    │       └──→ 普通目录（无工具仓特征、无实例特征）
    │               → 继续
    │
    ├──→ 【自动】推断项目名称
    │       ├──→ 用户显式提供名称 → 使用该名称
    │       └──→ 用户未提供 → 使用当前目录名（去除特殊字符）
    │
    ├──→ 【询问】关键决策点 1：项目领域
    │       └──→ 选项：product / research / personal / engineering / other
    │
    ├──→ 【自动】根据领域应用推荐配置（见第 2 节领域配置表）
    │       └──→ 预填 ingest_types、link_style、默认模板、推荐功能开关
    │
    ├──→ 【询问】关键决策点 2：是否自定义模板
    │       ├──→ "使用默认模板？" → 默认配置，跳过模板步骤
    │       └──→ "我要自定义模板" → 进入第 3 节模板自定义流程
    │
    ├──→ 【自动】执行 polywiki init <name>（不带 --json，使用交互式向导）
    │       └──→ 向导已预填推荐值，用户只需确认或微调
    │
    ├──→ 【自动】执行初始化后自检清单（见第 4 节）
    │       └──→ 全部通过 → 向用户报告初始化完成
    │       └──→ 任一失败 → 向用户报告并提供修复方案
    │
    └──→ 【自动】初始化 Git（如尚未初始化）
            └──→ git init && git config user.name/email && git add . && git commit -m "initial"
```

### 1.3 关键决策点定义

以下场景 AI Agent **不得**自动决定，必须显式询问用户：

| # | 决策点 | 原因 | 询问话术示例 |
|---|--------|------|-------------|
| 1 | 项目领域 | 决定后续所有推荐配置（ingest 类型、链接风格、功能开关） | "这个项目的主要领域是什么？选项：product / research / personal / engineering / other" |
| 2 | 是否自定义模板 | 涉及用户内容管理偏好，默认模板已覆盖 80% 场景 | "是否使用默认模板（meeting、decision、note）？还是自定义模板？" |
| 3 | 是否覆盖已有实例 | 数据安全风险，可能导致用户数据丢失 | "检测到当前目录已有 PolyWiki 实例，覆盖将删除现有数据。是否继续？" |
| 4 | 实例创建位置 | 影响用户文件系统，Agent 不应擅自创建目录 | "wiki 实例应创建在哪个目录？（当前目录 / 指定路径）" |
| 5 | 自定义模板名称和章节 | 需要用户输入内容，Agent 无法推断 | "新模板叫什么名字？需要哪些必填章节？（建议 3-5 个）" |

### 1.4 目录类型判断逻辑

Agent 在执行任何操作前，必须先判断当前目录类型：

```python
# 伪代码 — Agent 应实现的判断逻辑
def detect_directory_type(path):
    has_tool_signs = any([
        (path / "src/polywiki").exists(),
        (path / "pyproject.toml").exists() and "polywiki" in read(path / "pyproject.toml"),
        (path / "rules").exists(),
    ])
    has_instance_signs = any([
        (path / ".polywiki").exists(),
        (path / "wiki").exists(),
        (path / "AGENTS.md").exists(),
    ])

    if has_tool_signs and has_instance_signs:
        return "AMBIGUOUS"  # 异常，停止并询问用户
    if has_tool_signs:
        return "TOOL_REPO"   # poly-llm-wiki 工具仓
    if has_instance_signs:
        return "INSTANCE"    # PolyWiki 实例仓
    return "NORMAL"         # 普通目录，可安全初始化
```

---

## 2. 领域配置推荐

根据用户选择的领域，Agent 自动预填向导选项。非关键选项不再询问用户。

| 用户领域 | ingest_types | link_style | 默认模板 | 推荐开启功能 |
|----------|-------------|------------|----------|-------------|
| product | meeting, decision, competitor, note | wikilink | meeting, decision, competitor | auto_summary, actions_file |
| engineering | decision, note, research | wikilink | decision, note | owner_inference |
| research | research, note, decision | markdown | research, note | auto_summary |
| personal | note, daily | wikilink | note, daily | — |
| other | meeting, decision, note | wikilink | meeting, decision, note | — |

**配置说明：**

- **ingest_types**：允许 `ingest` 命令处理的文档类型。不在列表中的类型即使文件名匹配也不会被使用。
- **link_style**：`wikilink`（`[[Page Title]]`）适合 Obsidian 等工具；`markdown`（`[Title](wiki/file.md)`）适合通用 Markdown 渲染器。
- **auto_summary**：会议笔记自动总结为最多 3 个要点。
- **actions_file**：行动项汇总到 `actions.md`。
- **owner_inference**：从 `"— Alice"` 签名行推断文档所有者。

**Agent 预填逻辑：**

```bash
# 用户选择 "product" 后，Agent 在调用 init 向导前无需额外操作
# 因为交互式向导会基于全局配置和默认值自动呈现
# Agent 只需告知用户："已根据 product 领域预填推荐配置，您可以在向导中微调"

polywiki init my-product-wiki
# 向导会显示预填的默认值，用户按 Enter 即可快速通过
```

---

## 3. 模板自定义完整流程

当用户在决策点 2 选择"自定义模板"时，按以下流程执行：

### 3.1 判断模板类型

```
【询问】用户想记录什么类型的内容？
    │
    ├──→ 与现有模板（meeting / decision / note）匹配
    │       └──→ 【自动】列出现有模板章节
    │       └──→ 【询问】"现有模板已覆盖，是否需要微调章节？"
    │               ├──→ "不需要" → 使用现有模板，流程结束
    │               └──→ "需要微调" → 进入 3.3 微调流程
    │
    └──→ 全新内容类型
            │
            ├──→ 【询问】模板名称？（如：competitor、retro、interview）
            ├──→ 【询问】必填章节？（引导用户列出 3-5 个）
            ├──→ 【自动】创建 schema/templates/<name>.md
            ├──→ 【自动】编辑 AGENTS.md 注册模板规则
            ├──→ 【自动】创建测试 raw 文件验证匹配
            └──→ 【自动】向用户展示验证结果
```

### 3.2 创建新模板（Agent 可执行）

```bash
# 1. 创建模板文件（以竞品分析为例）
cat > schema/templates/competitor.md <<'EOF'
# {{ title }}

## Overview

## Strengths

## Weaknesses

## Threat Level

## Action Items
EOF

# 2. 编辑 AGENTS.md 注册模板规则
# 在 AGENTS.md 的 templates 部分添加：
# templates:
#   competitor:
#     required_sections:
#       - Overview
#       - Strengths
#       - Weaknesses
#       - Threat Level
#       - Action Items

# 3. 确保 competitor 在 ingest_types 中
# 编辑 AGENTS.md 的 project.ingest_types，添加 competitor

# 4. 创建测试 raw 文件验证
cat > raw/test-competitor-acme.md <<'EOF'
# Acme Corp Analysis

Strengths: Strong brand, global presence
Weaknesses: Slow feature release
Threat Level: High
EOF

# 5. 测试 ingest 匹配
polywiki ingest raw/test-competitor-acme.md --json
```

### 3.3 微调现有模板章节

```bash
# 以 meeting 模板为例，用户想增加 "Follow-up" 章节

# 1. 编辑模板文件
vim schema/templates/meeting.md
# 在 Action Items 后添加 ## Follow-up

# 2. 同步更新 AGENTS.md
cat >> AGENTS.md <<'EOF'
templates:
  meeting:
    required_sections:
      - Attendees
      - Summary
      - Decisions
      - Action Items
      - Follow-up
EOF

# 3. 验证
polywiki ingest raw/some-meeting.md --json
polywiki manifest <batch-id> --json
```

### 3.4 模板三层覆盖机制

模板解析采用三层覆盖（后层优先）：

1. **打包模板**（`src/polywiki/assets/templates/`）：PolyWiki 内置默认模板
2. **全局模板**（`~/.polywiki/global/templates/`）：用户级自定义，跨项目共享
3. **项目模板**（`<project>/schema/templates/`）：项目级自定义，仅当前项目使用

模板查找时按上述顺序遍历，后发现的同名模板覆盖先发现的。

---

## 4. 初始化后自检清单（强制执行）

AI Agent 在 `init` 完成后**必须**自动执行以下检查。任一检查失败，向用户报告并提供修复方案。

```markdown
- [ ] `polywiki --help` 可正常执行
- [ ] `raw/` 目录已创建
- [ ] `wiki/` 目录已创建
- [ ] `.polywiki/preview/` 目录已创建
- [ ] `schema/templates/` 目录已创建且包含默认模板
- [ ] `AGENTS.md` 存在且 YAML 可解析
- [ ] `git init` 已完成（confirm 依赖 Git）
- [ ] `git config user.name` 和 `user.email` 已设置
- [ ] `polywiki ingest` 测试可正常执行
```

**Agent 可执行的自检脚本：**

```bash
#!/bin/bash
# PolyWiki 初始化自检脚本
# 在实例根目录执行

PROJECT_DIR="${1:-.}"
cd "$PROJECT_DIR" || exit 1
ERRORS=0

check() {
    if eval "$2" >/dev/null 2>&1; then
        echo "[PASS] $1"
    else
        echo "[FAIL] $1"
        ERRORS=$((ERRORS + 1))
    fi
}

check "polywiki CLI 可用" "polywiki --help"
check "raw/ 目录存在" "test -d raw"
check "wiki/ 目录存在" "test -d wiki"
check ".polywiki/preview/ 目录存在" "test -d .polywiki/preview"
check "schema/templates/ 目录存在" "test -d schema/templates"
check "AGENTS.md 存在" "test -f AGENTS.md"
check "AGENTS.md YAML 可解析" "python -c \"import yaml; yaml.safe_load(open('AGENTS.md'))\""
check "Git 已初始化" "test -d .git"
check "Git user.name 已设置" "test -n \"\$(git config user.name)\""
check "Git user.email 已设置" "test -n \"\$(git config user.email)\""

if [ $ERRORS -eq 0 ]; then
    echo ""
    echo "所有检查通过。PolyWiki 实例初始化完成。"
else
    echo ""
    echo "$ERRORS 项检查失败。请根据上方 [FAIL] 提示修复。"
    exit 1
fi
```

**常见自检失败及修复：**

| 失败项 | 原因 | 修复方案 |
|--------|------|----------|
| `polywiki CLI 可用` | 未安装或 PATH 问题 | 重新执行 `python -m pip install -e .` |
| `AGENTS.md YAML 可解析` | 向导输出异常或文件损坏 | 手动检查 YAML 语法，或重新运行 `polywiki init` |
| `Git 已初始化` | 未执行 `git init` | 执行 `git init` |
| `Git user.name 已设置` | Git 全局配置缺失 | `git config user.name "Your Name"` |
| `polywiki ingest 测试` | 模板或配置问题 | 检查 `AGENTS.md` 中的 `ingest_types` 和 `templates` |

---

## 5. 快速上手检查清单（初始化后使用）

在帮助用户管理已初始化的 PolyWiki 实例前，按以下顺序检查：

1. **确认上下文**：当前目录是 PolyWiki 实例仓（有 `AGENTS.md`、`.polywiki/preview/`、`wiki/`），不是工具仓。
2. **检查 Git 状态**：`wiki/` 必须是干净的（无未提交变更），否则 `confirm` 会失败。
3. **确认 AGENTS.md 存在**：这是项目的规则文件，包含模板配置、禁止术语等。
4. **检查 raw/ 内容**：确认用户要 ingest 的文件在 `raw/` 中且格式支持（`.md`、`.txt`、`.html`）。
5. **执行标准工作流**：`ingest` → `manifest` → `diff` → 审查 → `confirm` 或 `abort`。

---

## 6. CLI 命令完全参考

PolyWiki CLI 提供 7 个命令，全部支持 `--json` 输出机器可读格式。

### 6.1 `polywiki init <project>`

初始化一个新的 PolyWiki 实例。

**用途**：创建项目骨架，包括 `raw/`、`wiki/`、`.polywiki/preview/`、`schema/templates/` 目录和 `AGENTS.md` 规则文件。

**参数**：

| 参数 | 类型 | 说明 |
|------|------|------|
| `project` | 位置参数 | 项目名称，用作目录名 |
| `--json` | 选项 | 输出机器可读 JSON |

**示例**：

```bash
# 交互式初始化（推荐，Agent 初始化剧本使用）
polywiki init my-notes

# 非交互式（使用全局默认值）
polywiki init my-notes --json
```

**交互式向导选项**（详见第 7 节）：

- 项目名称
- 领域（product / research / personal / engineering / other）
- 常用摄入类型
- Wiki 链接风格（wikilink / markdown）
- 所有者推断、自动摘要、行动项汇总等开关
- 禁止术语列表

**输出**：

```
Initialized PolyWiki project at /path/to/my-notes
```

---

### 6.2 `polywiki ingest <path>`

将 `raw/` 中的原始笔记编译成预览批次。

**用途**：扫描指定路径（文件或目录），根据内容自动匹配模板，生成预览 Markdown 和 manifest。

**参数**：

| 参数 | 类型 | 说明 |
|------|------|------|
| `path` | 位置参数 | `raw/` 中的文件或目录路径 |
| `--json` | 选项 | 输出机器可读 JSON |

**示例**：

```bash
# 摄入单个文件
polywiki ingest raw/meeting.md

# 摄入整个目录
polywiki ingest raw/2024-Q1/

# JSON 输出（Agent 推荐）
polywiki ingest raw/meeting.md --json
```

**输出**：

```
Preview batch <uuid> ready.
Preview: .polywiki/preview/<uuid>
Manifest: .polywiki/preview/<uuid>/manifest.json
Pages proposed: 3
```

**JSON 输出字段**：

- `batch_id`：批次 UUID
- `status`：固定为 `"preview_ready"`
- `preview_path`：预览目录相对路径
- `manifest_path`：manifest 文件相对路径
- `files_proposed`：提议的页面数
- `pages`：页面列表（含 `path`、`title`、`is_new`）
- `warnings`：警告列表（如有）

**支持的文件格式**：`.md`、`.txt`、`.html`

---

### 6.3 `polywiki manifest <batch-id>`

验证预览批次的 manifest。

**用途**：检查 manifest 的完整性、路径合法性、模板引用正确性，并输出验证结果。

**参数**：

| 参数 | 类型 | 说明 |
|------|------|------|
| `batch_id` | 位置参数 | 预览批次 UUID |
| `--json` | 选项 | 输出机器可读 JSON |

**示例**：

```bash
polywiki manifest <batch-id> --json
```

**验证内容**：

- manifest 版本号匹配（当前 `"0.1"`）
- batch_id 是有效 UUIDv4 且与目录名一致
- 所有变更路径在 `wiki/` 下
- 无重复路径
- `create`/`update`/`delete` 动作合法（如不能删除不存在的文件）
- 模板引用存在于 `AGENTS.md` 中
- 必填章节存在（按模板规则）
- 禁止术语检查

**输出状态**：

- `"manifest_ready"`：验证通过
- `"manifest_ready_with_warnings"`：验证通过但有警告

---

### 6.4 `polywiki diff <batch-id>`

生成预览批次与当前 `wiki/` 的差异报告。

**用途**：以 unified diff 格式展示每个变更文件的增删改，供审查使用。

**参数**：

| 参数 | 类型 | 说明 |
|------|------|------|
| `batch_id` | 位置参数 | 预览批次 UUID |
| `--json` | 选项 | 输出机器可读 JSON |

**示例**：

```bash
# 人类可读 diff
polywiki diff <batch-id>

# JSON 格式（含结构化 diff）
polywiki diff <batch-id> --json
```

**JSON 输出字段**：

- `batch_id`：批次 UUID
- `status`：固定为 `"diff_ready"`
- `changes`：变更列表，每项含 `path`、`action`、`diff`、`is_new`
- `warnings`：验证警告

---

### 6.5 `polywiki confirm <batch-id>`

将验证通过的预览批次写入 `wiki/`。

**用途**：这是**唯一**将内容写入 `wiki/` 的命令。执行前会检查 Git 工作树是否干净。

**参数**：

| 参数 | 类型 | 说明 |
|------|------|------|
| `batch_id` | 位置参数 | 预览批次 UUID |
| `--json` | 选项 | 输出机器可读 JSON |

**示例**：

```bash
polywiki confirm <batch-id> --json
```

**执行流程**：

1. 检查 `wiki/` Git 工作树是否干净（无未提交变更）
2. 验证 manifest（同 `manifest` 命令）
3. 备份当前 `wiki/` 到临时目录
4. 应用所有变更到 `wiki/`
5. 生成/合并 `wiki/index.md`
6. Git stage `wiki/` 并创建 commit
7. 提交信息格式：`[polywiki] confirm <batch-id>`，附加 index 合并说明

**失败回滚**：如果任何步骤失败，自动恢复 `wiki/` 到之前状态并 unstage。

**输出**：

```
Applied batch <batch-id> in commit <short-hash>
```

**JSON 输出字段**：

- `batch_id`：批次 UUID
- `status`：固定为 `"applied"`
- `commit_hash`：Git commit 短哈希
- `files_written`：写入的文件数

**常见错误**：

- `dirty_working_tree`：`wiki/` 有未提交变更，需先 commit 或 stash
- `manifest_validation_error`：manifest 验证失败
- `git_commit_failed`：Git commit 失败，已自动回滚

---

### 6.6 `polywiki abort <batch-id>`

丢弃预览批次。

**用途**：删除预览目录，恢复 `wiki/` 到 HEAD（如有未提交的 wiki 变更）。

**参数**：

| 参数 | 类型 | 说明 |
|------|------|------|
| `batch_id` | 位置参数 | 预览批次 UUID |
| `--json` | 选项 | 输出机器可读 JSON |

**示例**：

```bash
polywiki abort <batch-id> --json
```

**输出**：

```
Aborted batch <batch-id>
```

---

### 6.7 `polywiki cleanup [--days <n>]`

清理过期的预览批次。

**用途**：删除超过保留天数的旧预览目录，默认 30 天。

**参数**：

| 参数 | 类型 | 说明 |
|------|------|------|
| `--days` | 选项 | 保留天数（默认 30，最小 0） |
| `--json` | 选项 | 输出机器可读 JSON |

**示例**：

```bash
# 清理超过 30 天的预览
polywiki cleanup

# 清理超过 7 天的预览
polywiki cleanup --days 7

# 保留所有（仅查看）
polywiki cleanup --days 0
```

**JSON 输出字段**：

- `status`：固定为 `"cleanup_complete"`
- `retention_days`：使用的保留天数
- `deleted_count`：删除的批次数
- `retained_count`：保留的批次数
- `deleted_batches`：删除的批次 ID 列表
- `retained_batches`：保留的批次 ID 列表

---

## 7. 交互式向导使用指南

`polywiki init` 的交互式向导包含以下步骤：

| 步骤 | 问题 | 选项/类型 | 默认值 |
|------|------|-----------|--------|
| 1 | 项目名称是什么？ | 文本 | 命令行传入的 `project` 参数 |
| 2 | 项目的主要领域是什么？ | `product` / `research` / `personal` / `engineering` / `other` | 全局配置中的 `domain` 或 `"other"` |
| 3 | 最常摄入的文档类型有哪些？ | 逗号分隔的多选 | `meeting, decision, note` |
| 4 | 偏好的 Wiki 链接风格是什么？ | `wikilink` / `markdown` | 全局配置中的 `link_style` 或 `"wikilink"` |
| 5 | 是否从签名行推断文档所有者？ | 是/否 | 全局配置中的 `owner_inference` 或 `false` |
| 6 | 会议笔记是否自动总结为最多 3 个要点？ | 是/否 | 全局配置中的 `auto_summary` 或 `false` |
| 7 | 行动项是否汇总到 `actions.md`？ | 是/否 | 全局配置中的 `actions_file` 或 `false` |
| 8 | 是否有禁止进入 Wiki 的术语？ | 逗号分隔的文本列表 | 全局配置中的 `banned_terms` 或空列表 |

**Agent 操作建议**：

- 如果用户没有特殊偏好，接受所有默认值即可快速初始化。
- `--json` 模式跳过交互式向导，直接使用全局默认值生成 `AGENTS.md`。
- 初始化后务必提醒用户执行 `git init` 和首次 commit（见第 4 节自检清单）。

---

## 8. 模板系统

### 8.1 三层模板架构

模板解析采用三层覆盖机制（后层优先）：

1. **打包模板**（`src/polywiki/assets/templates/`）：PolyWiki 内置的默认模板
2. **全局模板**（`~/.polywiki/global/templates/`）：用户级自定义模板，跨项目共享
3. **项目模板**（`<project>/schema/templates/`）：项目级自定义模板，仅当前项目使用

模板查找时按上述顺序遍历，后发现的同名模板覆盖先发现的。

### 8.2 模板格式

模板是普通的 Markdown 文件，以 `.md` 为后缀，存放在模板目录中。模板通过 `## ` 二级标题定义**必填章节**。

**示例模板**（`schema/templates/meeting.md`）：

```markdown
# {{ title }}

## Attendees

## Summary

## Decisions

## Action Items
```

### 8.3 默认模板规则

`AGENTS.md` 中预定义了以下默认模板规则：

| 模板名 | 必填章节 |
|--------|----------|
| `meeting` | Attendees, Summary, Decisions, Action Items |
| `decision` | Context, Options, Decision, Consequences |
| `note` | Summary, Key Points |

### 8.4 自定义模板

Agent 可以帮助用户创建自定义模板：

1. 在 `schema/templates/` 下创建 `.md` 文件，文件名即模板名
2. 用 `## ` 标题定义章节
3. 模板自动生效，无需重启

**示例**：创建竞品分析模板

```bash
cat > schema/templates/competitor.md <<'EOF'
# {{ title }}

## Overview

## Strengths

## Weaknesses

## Threat Level

## Action Items
EOF
```

然后在 `AGENTS.md` 的 `templates` 部分添加规则（可选，用于强制章节检查）：

```yaml
templates:
  competitor:
    required_sections:
      - Overview
      - Strengths
      - Weaknesses
      - Threat Level
      - Action Items
```

### 8.5 模板自动匹配

`ingest` 命令根据文件名和内容关键词自动推荐模板：

**文件名关键词**（权重 4 分）：

| 模板 | 关键词 |
|------|--------|
| `meeting` | `meeting`, `会议`, `sync`, `standup` |
| `decision` | `decision`, `决策`, `adr` |
| `competitor` | `competitor`, `竞品`, `benchmark` |
| `research` | `research`, `调研`, `study` |
| `daily` | `daily`, `日报`, `journal` |

**内容关键词**（权重 2 分/个）：

| 模板 | 关键词 |
|------|--------|
| `meeting` | `参会人`, `会议`, `议题`, `attendees`, `agenda`, `standup` |
| `decision` | `决策`, `决定`, `decision`, `options`, `consequences`, `adr` |
| `competitor` | `竞品`, `benchmark`, `competitor`, `comparison` |
| `research` | `调研`, `research`, `study`, `findings`, `hypothesis` |
| `daily` | `日报`, `journal`, `today`, `yesterday`, `blocked` |
| `note` | `summary`, `note`, `key points`, `记录` |

匹配逻辑：

- 先按文件名匹配得到初始建议
- 再按内容关键词为所有允许的类型打分
- 综合得分最高的作为最终推荐
- 如果得分最高的与文件名建议不同，会生成 `ambiguous_classification` 警告
- 如果没有任何关键词匹配，会生成 `low_confidence_template` 警告

---

## 9. 标准工作流

PolyWiki 的核心工作流是 **raw/ → ingest → preview → review → confirm**：

```
┌─────────┐    ingest     ┌─────────────────────────────────┐    manifest/diff    ┌──────────┐
│  raw/   │ ────────────→ │ .polywiki/preview/<batch-id>/ │ ────────────────→ │  review  │
│ 笔记    │               │ wiki/ (预览) + manifest.json   │                   │  审查    │
└─────────┘               └─────────────────────────────────┘                   └──────────┘
                                                                      │
                                      ┌────────────────────────────────┘
                                      │ confirm / abort
                                      ▼
                              ┌───────────────┐
                              │     wiki/     │
                              │  (规范知识库)  │
                              │  + Git commit │
                              └───────────────┘
```

### 9.1 完整工作流示例

```bash
# 1. 初始化项目（如尚未初始化）
polywiki init my-wiki
cd my-wiki

# 2. 初始化 Git（必须！confirm 依赖 Git）
git init
git config user.email "agent@example.com"
git config user.name "PolyWiki Agent"
git add .
git commit -m "initial"

# 3. 添加原始笔记
cat > raw/weekly-sync.md <<'EOF'
# Weekly Sync

Attendees: Alice, Bob, Carol
Agenda: Launch blockers

## Decisions
- Delay launch by 1 week

## Action Items
- Alice: Fix login bug
EOF

# 4. 编译成预览批次
polywiki ingest raw/weekly-sync.md --json
# 输出：batch_id = <uuid>

# 5. 验证 manifest
polywiki manifest <uuid> --json

# 6. 查看 diff
polywiki diff <uuid>

# 7. 审查预览（Agent 可读取并展示给用户）
cat .polywiki/preview/<uuid>/wiki/meeting_weekly_sync.md

# 8. 确认写入 wiki/
polywiki confirm <uuid> --json

# 9. 查看 Git 历史
git log --oneline --max-count=3
```

### 9.2 预览目录结构

每个批次在 `.polywiki/preview/<batch-id>/` 下创建：

```
.polywiki/preview/<batch-id>/
├── manifest.json      # 变更清单（机器可读）
└── wiki/              # 预览文件（可直接编辑）
    ├── meeting_weekly_sync.md
    └── index.md       #（如适用）
```

**Agent 可以在 confirm 前编辑预览文件**：直接修改 `.polywiki/preview/<batch-id>/wiki/*.md`，然后重新运行 `manifest` 和 `diff` 验证变更。

### 9.3 索引自动管理

`confirm` 时自动处理 `wiki/index.md`：

- 如果 manifest 中包含 `wiki/index.md` 的变更，使用 manifest 中的内容作为基础
- 否则自动生成索引，包含所有 `wiki/*.md` 页面的链接
- 根据 `AGENTS.md` 中的 `link_style` 渲染链接：
  - `wikilink`：`[[Page Title]]`
  - `markdown`：`[Page Title](wiki/filename.md)`
- 合并过程中会检查死链并发出警告

---

## 10. 常见场景指南

### 10.1 会议记录

**场景**：用户有会议笔记需要整理进 wiki。

```bash
# 写入 raw/
cat > raw/meeting-2024-01-15.md <<'EOF'
# Sprint Planning

Attendees: Alice, Bob
- Decide to prioritize performance
- Action: Bob to profile API endpoints
EOF

# ingest 会自动识别为 meeting 模板
polywiki ingest raw/meeting-2024-01-15.md --json

# 审查后确认
polywiki confirm <batch-id> --json
```

**预期输出**：`wiki/meeting_sprint_planning.md`，包含 Attendees、Summary、Decisions、Action Items 章节。

### 10.2 决策文档

**场景**：记录技术决策（ADR）。

```bash
cat > raw/adr-cache-strategy.md <<'EOF'
# Cache Strategy Decision

We evaluated Redis vs in-memory caching.
Decision: Use Redis for session cache, in-memory for hot data.
Consequences: + scalability, - operational complexity
EOF

polywiki ingest raw/adr-cache-strategy.md --json
polywiki confirm <batch-id> --json
```

**文件名关键词**：`adr` 会自动匹配 `decision` 模板。

### 10.3 日常笔记

**场景**：零散的知识记录。

```bash
cat > raw/react-hooks-note.md <<'EOF'
# React Hooks Patterns

Key Points:
- useEffect cleanup runs before re-render
- useCallback memoizes functions
EOF

polywiki ingest raw/react-hooks-note.md --json
```

### 10.4 竞品分析

**场景**：收集竞品信息。

```bash
# 先创建竞品模板（如不存在）
cat > schema/templates/competitor.md <<'EOF'
## Overview

## Strengths

## Weaknesses

## Threat Level
EOF

# 确保 competitor 在 ingest_types 中
# 编辑 AGENTS.md 添加 competitor 到 project.ingest_types

cat > raw/competitor-acme.md <<'EOF'
# Acme Corp Analysis

Strengths: Strong brand, global presence
Weaknesses: Slow feature release
Threat Level: High
EOF

polywiki ingest raw/competitor-acme.md --json
```

### 10.5 批量摄入

**场景**：一次性处理整个目录。

```bash
# raw/ 下有多个文件
polywiki ingest raw/2024-Q1/ --json

# 查看生成了多少页面
# JSON 输出中的 files_proposed 字段
```

**注意**：批量摄入会为每个支持的文件生成独立的页面提议，全部打包到一个批次中。

### 10.6 更新现有页面

**场景**：修改已存在于 `wiki/` 中的页面。

```bash
# 编辑 raw/ 中的源文件
cat >> raw/meeting-weekly-sync.md <<'EOF'

## Follow-up
- Bug fixed in v1.2
EOF

# 重新 ingest
polywiki ingest raw/meeting-weekly-sync.md --json

# diff 会显示更新内容
polywiki diff <batch-id>

# 确认更新
polywiki confirm <batch-id> --json
```

`manifest` 验证会自动将 `create` 动作调整为 `update`（如果目标文件已存在）。

---

## 11. 故障排除

### 11.1 常见错误及解决

| 错误代码 | 原因 | 解决方案 |
|----------|------|----------|
| `dirty_working_tree` | `wiki/` 有未提交的 Git 变更 | 先执行 `git add wiki/ && git commit -m "..."` 或 `git stash` |
| `empty_raw` | 摄入路径下没有支持的文件 | 确认文件存在且后缀为 `.md`、`.txt` 或 `.html` |
| `preview_not_found` | 批次 UUID 不存在 | 检查 `.polywiki/preview/` 目录下的批次列表 |
| `manifest_validation_error` | manifest 格式错误 | 检查 `.polywiki/preview/<batch>/manifest.json` 的 JSON 格式 |
| `template_missing` | manifest 引用了未定义的模板 | 在 `AGENTS.md` 的 `templates` 部分添加该模板，或修改 manifest 中的模板名 |
| `agents_validation_error` | `AGENTS.md` YAML 格式错误 | 检查 `AGENTS.md` 的 YAML 语法和字段类型 |
| `yaml_parse_error` | YAML 解析失败 | 检查 `AGENTS.md` 或全局规则文件的 YAML 语法 |
| `git_commit_failed` | Git commit 失败 | 检查 Git 配置（user.name / user.email），确认仓库已初始化 |

### 11.2 找回批次 ID

```bash
# 列出所有预览批次
ls -lt .polywiki/preview/

# 或查看最近的批次
ls -t .polywiki/preview/ | head -1
```

### 11.3 预览文件手动编辑后重新验证

```bash
# 编辑预览文件
vim .polywiki/preview/<batch-id>/wiki/some_page.md

# 重新验证 manifest（编辑后的内容会自动从预览文件读取）
polywiki manifest <batch-id> --json

# 查看更新后的 diff
polywiki diff <batch-id>
```

### 11.4 恢复误确认的批次

PolyWiki 的所有 `confirm` 操作都是 Git commit，可以直接回滚：

```bash
# 查看最近的 commit
git log --oneline --max-count=5

# 回滚到上一个 commit
git revert HEAD
# 或
git reset --hard HEAD~1
```

### 11.5 清理磁盘空间

```bash
# 查看预览占用
du -sh .polywiki/preview/

# 清理所有超过 30 天的预览
polywiki cleanup

# 立即清理所有预览（谨慎！）
polywiki cleanup --days 0
```

---

## 12. 安全边界

### 12.1 wiki/ 写入规则

- **唯一写入入口**：只有 `polywiki confirm` 能将内容写入 `wiki/`
- **必须验证**：`confirm` 前必须先通过 `manifest` 验证
- **必须审查**：`confirm` 前建议先通过 `diff` 查看变更
- **Git 前提**：`wiki/` 必须处于干净的 Git 状态，否则 `confirm` 拒绝执行
- **自动备份**：`confirm` 执行前自动备份 `wiki/`，失败时自动恢复

### 12.2 Git 要求

- 项目必须初始化 Git（`git init`）
- `wiki/` 目录必须在 Git 跟踪下
- `confirm` 会创建 commit message：
  - Subject：`[polywiki] confirm <batch-id>`
  - Body：索引更新说明（如 `[polywiki] auto-regenerated index.md`）

### 12.3 Agent 操作守则

1. **绝不直接写入 `wiki/`**：始终通过 `ingest` → `confirm` 工作流
2. **确认前展示 diff**：向用户展示 `polywiki diff` 的输出，让用户了解变更内容
3. **处理警告**：`manifest` 和 `diff` 中的警告必须向用户说明
4. **保留预览直到确认**：不要在 `confirm` 前删除预览批次
5. **异常时回退**：如果 `confirm` 失败，检查错误代码并指导用户修复，不要重复尝试
6. **环境变量敏感信息**：不要在 `raw/` 或任何笔记中放入 API key、密码等敏感信息

### 12.4 错误处理 JSON 格式

所有命令的错误输出遵循统一格式：

```json
{
  "status": "error",
  "error_code": "dirty_working_tree",
  "message": "Uncommitted changes in wiki/. Please commit or stash before confirming.",
  "details": []
}
```

Agent 解析错误时应优先使用 `error_code` 进行程序化判断，其次使用 `message` 向用户展示。
