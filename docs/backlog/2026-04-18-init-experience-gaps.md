# Backlog: 初始化与用户体验缺口

> 来源: stark-llm-wiki 初始化 Dogfooding 会话
> 日期: 2026-04-18
> 报告人: Claude Code

---

## 概述

在初始化新的 PolyWiki 实例 (`stark-llm-wiki`) 过程中，在 init、ingest 和 confirm 工作流中遇到了 10 个不同的问题。本 Backlog 按主题和严重程度分组，供排期参考。

---

## P0 — 关键用户体验 / 安全缺口

### 13. 初始化 ingest 流程缺少固定脚本控制，过度依赖大模型

**当前行为:** 初始化后的首次 ingest 流程没有标准化的固定脚本控制。schema 生成、文件遍历、格式校验等确定性环节与内容理解、分类、摘要等智力判断环节混为一体，全部依赖大模型调用。这导致：
1. 不必要的 LLM 调用成本（确定性环节本可用代码完成）
2. 结果不一致（同样的文件每次 ingest 可能得到不同的 schema）
3. 延迟高（每个文件都要等待 LLM 响应）
4. 可靠性差（网络波动或模型故障会阻断整个流程）

**期望行为:** 建立"固定脚本控制确定性环节，大模型只处理智力判断"的分层架构：

```
ingest 流程分层:
┌─────────────────────────────────────────┐
│  Layer 1: 固定脚本 (Deterministic)      │
│  - 文件遍历与发现 (os.walk/glob)        │
│  - 文件类型检测 (mime/type inference)   │
│  - Schema 结构生成 (基于模板/规则)      │
│  - 格式校验 (frontmatter 完整性)        │
│  - 链接提取与规范化 (正则/wikilink)     │
│  - 文件名/路径规范化                    │
├─────────────────────────────────────────┤
│  Layer 2: 大模型 (Cognitive)            │
│  - 内容理解与主题分类                   │
│  - 智能摘要生成                         │
│  - 语义关联推断                         │
│  - 质量评估与标记                       │
│  - 冲突解决建议                         │
└─────────────────────────────────────────┘
```

**具体要求:**
1. **Schema 生成脚本化**: 基于 `config.yaml` 中定义的 `ingest_types` 和 `templates`，用 Python 代码生成对应的 JSON Schema，不调用 LLM。例如：
   ```python
   # scripts/generate_schema.py — 确定性脚本
   def generate_schema(ingest_type, template_config):
       """基于模板配置生成 JSON Schema，零 LLM 调用"""
       schema = {
           "$schema": "http://json-schema.org/draft-07/schema#",
           "type": "object",
           "required": ["frontmatter", "body"],
           "properties": {
               "frontmatter": {
                   "type": "object",
                   "required": ["type", "title", "date"] + template_config["required_sections"],
                   ...
               }
           }
       }
       return schema
   ```

2. **文件预处理脚本化**: 在送入 LLM 之前，用代码完成所有预处理：
   - 提取 frontmatter（YAML 解析）
   - 检测缺失的 required_sections
   - 规范化 wikilink 格式
   - 提取现有标签和分类

3. **LLM 调用最小化**: 只在以下环节调用大模型：
   - 为文档生成智能摘要（当 `auto_summary: true`）
   - 推断文档间的语义关联
   - 内容质量评估和标记建议
   - 用户明确要求 AI 辅助分析时

4. **成本与可靠性监控**: 每次 ingest 输出统计信息：
   ```
   ingest 完成统计:
   - 文件处理: 15 个
   - 脚本层操作: 45 次 (0 成本)
   - LLM 调用: 3 次 (摘要生成)
   - 预估成本: $0.0045
   - 总耗时: 2.3s (脚本 0.1s + LLM 2.2s)
   ```

**为什么重要:** 这是 PolyWiki 的核心架构原则之一。确定性操作用代码，智力判断用 LLM，既降低成本又提高可靠性。当前全部依赖 LLM 的设计违背了"本地优先、高效可控"的产品定位。

---

### 12. `init` 生成的 `AGENTS.md` 内容格式错误

**当前行为:** `polywiki init` 生成的 `AGENTS.md` 内容是 YAML 配置格式（类似 `.polywiki/config.yaml`），而非 AI 代理可用的指令文档。例如：

```yaml
version: '0.1'
project:
  name: .
  domain: other
  ingest_types:
  - meeting
  - decision
  - note
  link_style: wikilink
  # ...
```

**期望行为:** `AGENTS.md` 应是一份面向 AI 代理的 Markdown 指令文档，内容应包括：
1. 项目身份与上下文（名称、领域、工作流）
2. 目录结构与文件组织规范
3. 支持的 ingest 类型及其模板要求
4. 约束与质量标准（禁用术语、决策要求等）
5. 与 `CLAUDE.md` 的互补关系说明
6. 安全不变量（`wiki/` 写入需确认等）

内容应基于初始化时收集的项目信息（项目名称、领域、ingest 类型、模板、约束等）动态生成人类/AI 可读的 Markdown，而不是直接 dump YAML。

**为什么重要:** AI 代理读取 `AGENTS.md` 是为了理解项目规范和工作流。YAML 配置对代理无指导意义，导致代理无法理解项目规则，破坏 AI 协作体验。

---

### 1. 目录已存在时 `init` 使用绝对路径失败

**当前行为:** 如果目录已存在，`polywiki init /projects/stark-llm-wiki` 抛出 `[Errno 2] No such file or directory`。

**期望行为:** 应检测到已有目录并原地初始化，或打印清晰消息提示用户使用 `polywiki init .`。

**复现步骤:**
```bash
mkdir -p /projects/stark-llm-wiki
polywiki init /projects/stark-llm-wiki
# → {"status":"error","error_code":"init_failed","message":"[Errno 2] No such file or directory"}
```

---

### 2. 在已有目录内运行 `init` 导致嵌套目录

**当前行为:** 在 `/projects/stark-llm-wiki/` 内部运行 `polywiki init stark-llm-wiki` 会创建 `/projects/stark-llm-wiki/stark-llm-wiki/`。

**期望行为:** 当当前目录名与参数匹配时，进行交互式确认，或自动检测并原地初始化。

**复现步骤:**
```bash
cd /projects/stark-llm-wiki
polywiki init stark-llm-wiki
# → 创建嵌套目录
```

---

### 3. `init` 未生成 CLAUDE.md

**当前行为:** 只创建了 `AGENTS.md`，没有生成 AI 上下文手册。

**期望行为:** 应在生成 `AGENTS.md` 的同时，生成一个最简的 `CLAUDE.md` 模板，涵盖目录结构、工作流、命令和领域上下文。

---

### 4. `confirm` 无需 preview 审阅即可成功

**当前行为:** 即使用户从未运行过 `diff` 或 `manifest`，`polywiki confirm <batch-id>` 也能立即应用。这破坏了"wiki/ 变更必须经过审阅后的显式确认"这一核心安全不变量。

**期望行为:** 如果批次未经审阅，`confirm` 应拒绝执行，并返回类似以下错误：
```json
{"status":"error","error_code":"preview_not_reviewed","message":"This batch has not been reviewed. Run 'polywiki diff <batch-id>' first."}
```

脚本/CI 场景可用 `--force` 标志绕过。

---

### 5. `confirm` 后没有使用引导

**当前行为:** 确认后，用户只看到 `{"status":"applied","files_written":12}`，没有任何下一步指引。

**期望行为:** 控制台输出应包含后续步骤：
```
✅ 12 个文件已确认到 wiki/

下一步:
1. 查看索引:   cat wiki/index.md
2. 全文搜索:   grep -r "关键词" wiki/
3. 在 Obsidian/Foam 中打开此目录，体验双向链接
4. 继续添加:   写入 raw/ → ingest → confirm
```

---

### 10. `init` 未自动运行 `git init`

**当前行为:** `polywiki init` 后，项目目录没有 `.git/` 仓库。用户必须手动运行 `git init`、配置 `user.email` 和 `user.name`、创建首次提交，`confirm` 才能正常工作（因为 `confirm` 依赖 Git 安全检查）。

**期望行为:**
1. `polywiki init` 应在项目目录自动运行 `git init`。
2. 如果系统未安装 `git`，打印清晰提示：
   ```
   ⚠️  未检测到 Git。PolyWiki 依赖 Git 进行安全检查。

   请安装 Git:
   - Ubuntu/Debian: sudo apt-get install git
   - macOS: brew install git
   - Windows: https://git-scm.com/download/win

   安装后运行: git init && git config user.email "you@example.com" && git config user.name "Your Name"
   ```
3. 如果 Git 已安装但未设置 `user.email` / `user.name`，提示用户配置。

**为什么重要:** PolyWiki 的核心安全不变量依赖 Git。没有 `git init`，`confirm` 会失败或行为异常，导致用户困惑。

### 11. `init` 未生成 `.gitignore`

**当前行为:** `polywiki init` 后，项目根目录没有 `.gitignore`。用户必须手动创建，否则临时目录（如 `.polywiki/`）和编辑器文件会暴露在 git 状态中。

**期望行为:**
1. `polywiki init` 应自动生成基础 `.gitignore`，包含：
   - `.polywiki/`（临时生成目录）
   - OS 文件（`.DS_Store`、`Thumbs.db`）
   - 编辑器临时文件（`.vscode/`、`.idea/`、`*.swp` 等）
2. `raw/` 目录**不应**被忽略，因为它是原始素材目录，需纳入版本控制。
3. 如果用户已存在自定义 `.gitignore`，应询问是否追加或保留原样。

---

## P1 — 安装与分发

### 6. 可编辑安装失败 (PEP 660)

**当前行为:** `pip install -e .` 因构建后端缺少 `build_editable` hook 而失败。

**错误信息:**
```
ERROR: Project has a 'pyproject.toml' and its build backend is missing the 'build_editable' hook.
Since it does not have a 'setup.py' nor a 'setup.cfg', it cannot be installed in editable mode.
```

**期望行为:** 支持开发者工作流的 `pip install -e .`。

---

### 7. 未发布到 PyPI

**当前行为:** 用户必须克隆仓库并从源码安装。

**期望行为:** `pip install polywiki` 可直接安装。

---

## P2 — 环境 / PATH

### 8. 安装后 `polywiki` 命令不在 PATH 中

**当前行为:** `pip install .` 后，shell PATH 中找不到 `polywiki`。

**临时方案:** `PYTHONPATH=/projects/poly-llm-wiki/src python3 -m polywiki`

**期望行为:** 安装后打印可执行文件完整路径，或提供 setup 脚本。

---

### 9. 虚拟环境缺少 pip

**当前行为:** 源码仓库自带的 `.venv` 缺少 pip。

**临时方案:** `python -m ensurepip --upgrade`

---

## P1 — PolyWiki 实例配置与自检

### 14. 初始化/升级后需自动检查实例配置完整性

**当前行为:** `polywiki init` 或未来可能的 `polywiki upgrade` 执行后，没有机制验证实例的关键配置（如 `.claude/skills/`、`AGENTS.md`、`CLAUDE.md` 等）是否完整、是否最新。

**期望行为:** 每次 `init` 或 `upgrade` 完成后，运行一次配置完整性检查，输出报告：

```
配置检查报告:
✅ .claude/skills/capture-feedback.md  — 存在且版本匹配
✅ AGENTS.md                          — 存在且 schema 有效
⚠️  CLAUDE.md                          — 存在但缺少 "Feedback Skill" 引用
❌ raw/feedback/                      — 目录缺失
```

**检查项包括但不限于:**
1. `.claude/skills/` 目录及内置 skill 文件是否存在、版本是否匹配
2. `AGENTS.md` 是否存在且 YAML schema 有效
3. `CLAUDE.md` 是否存在且包含必要的 PolyWiki 上下文说明
4. `raw/feedback/` 目录是否存在
5. `.gitignore` 是否正确配置（不忽略 `raw/`、忽略 `.polywiki/` 等）
6. Git 仓库是否已初始化

**升级场景:** 当 PolyWiki 工具版本升级后，实例内的 skill 文件可能需要同步更新。应提供：
- `polywiki upgrade` 命令：更新实例 skill 和模板
- `--dry-run` 模式：只报告差异，不实际修改
- 版本兼容性提示：如果实例配置过旧，提示需要升级

**为什么重要:** 实例仓是用户真正工作的环境，配置缺失或过期会导致 AI 代理行为不一致、skill 无法加载、安全规则失效等问题。主动检查比被动发现更友好。

---

### 15. PolyWiki 实例内所有 AI 操作应使用 Subagents 完成

**当前行为:** `AGENTS.md` 和 `CLAUDE.md` 未明确约束 AI 代理在 PolyWiki 实例中的工作方式。代理可能以单线程、全量上下文的方式处理任务，导致：
1. 上下文窗口快速耗尽（大量 raw/wiki 文件一次性加载）
2. 任务串行执行，延迟高
3. 缺乏并行能力（如同时处理多个文件的 ingest）
4. 错误隔离差（一个任务失败影响全部）

**期望行为:** 在实例初始化时生成的 `CLAUDE.md` 和 `AGENTS.md` 中，明确写入以下约束：

```markdown
## AI 代理工作模式约束

### Subagent-First 原则

在 PolyWiki 实例中执行任何涉及多文件、多步骤或长时间运行的任务时，**必须**使用 Subagents（子代理）模式：

1. **任务拆分**: 将复杂任务拆分为独立的子任务，每个子任务由一个 subagent 执行
2. **并行执行**: 无依赖的子任务并行派发，减少总耗时
3. **上下文隔离**: 每个 subagent 只接收其任务所需的最小上下文，避免窗口溢出
4. **错误隔离**: 单个 subagent 失败不影响其他子任务

### 强制使用 Subagents 的场景

以下操作**必须**使用 subagents：
- `ingest` 多个文件时 → 每个文件一个 subagent，或按批次并行
- 整理/重构 `wiki/` 目录结构时 → 每个目录/主题一个 subagent
- 批量更新模板或规则时 → 每个模板/规则一个 subagent
- 长时间运行的分析任务（如全文搜索、链接校验）→ 分片并行
- 任何涉及 >3 个文件修改的操作 → 拆分为 subagent 任务

### 例外场景

以下情况可 inline（内联）执行：
- 单次 `ingest` 单个文件
- 读取/查看单个文件内容
- 简单的状态查询（如 `polywiki status`）
- 用户明确的单步交互（如确认一个批次）
```

**为什么重要:** PolyWiki 实例随时间增长，文件数量和复杂度会持续增加。Subagent 模式是确保 AI 代理在实例中可扩展、高效、可靠工作的基础架构约束。在初始化时就建立这一规范，可以避免用户实例规模扩大后出现性能瓶颈。

---

