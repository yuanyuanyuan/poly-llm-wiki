# Backlog: 初始化与用户体验缺口

> 来源: stark-llm-wiki 初始化 Dogfooding 会话
> 日期: 2026-04-18
> 报告人: Claude Code

---

## 概述

在初始化新的 PolyWiki 实例 (`stark-llm-wiki`) 过程中，在 init、ingest 和 confirm 工作流中遇到了 10 个不同的问题。本 Backlog 按主题和严重程度分组，供排期参考。

---

## P0 — 关键用户体验 / 安全缺口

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

## 推荐行动计划

| 阶段 | 事项 | 工作量 |
|------|------|--------|
| Hotfix | #4 (confirm 审阅校验), #5 (confirm 后引导) | 小 |
| v1.2 | #1 (绝对路径 init), #2 (嵌套目录), #3 (CLAUDE.md 模板), #10 (自动 git init) | 中 |
| v1.3 | #6 (PEP 660), #7 (PyPI), #8 (PATH 提示) | 中 |
