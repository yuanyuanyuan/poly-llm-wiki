# Meta Rule: Identity

## Purpose

本规则定义 PolyWiki 的仓库身份模型，让 `AGENTS.md` 与 `CLAUDE.md` 可以引用同一个身份来源，而不是在多个入口重复解释。

## Repository Contexts

- **PolyWiki 工具仓库**：`poly-llm-wiki` 源码仓库，包含 `src/polywiki/`、`tests/`、`docs/`、`rules/`、`scripts/`、`.planning/` 等工具侧资产。
- **PolyWiki 实例仓库**：用户创建或 dogfooding 用的知识实例仓库，通常包含 `.polywiki/`、`raw/`、`wiki/`，承载真实内容与审阅结果。
- **未知仓库**：既不表现为工具仓，也不表现为实例仓的目录。在这种上下文中，代理不能默认套用工具规则或实例规则。

## Quick Detection

- 若目录中出现 `src/polywiki/`、`pyproject.toml`、`rules/`，优先判定为 **PolyWiki 工具仓库**。
- 若目录中出现 `.polywiki/`、`raw/`、`wiki/`，优先判定为 **PolyWiki 实例仓库**。
- 若工具仓信号与实例仓信号同时出现，视为异常混合上下文，必须停止并确认。
- 若 `src/polywiki/`、`pyproject.toml`、`.polywiki/`、`raw/`、`wiki/` 都不出现，则视为 **未知仓库**。

## Required Behavior

- `AGENTS.md` 应引用本文件，而不是在运行时合同中复制长篇身份说明。
- `CLAUDE.md` 可以扩展说明工具 vs 实例边界，但术语必须与本文件一致。
- PolyWiki 实例仓库涉及真实数据，安全要求高于工具仓库。
- 任何 `wiki/` 写入都必须经过显式确认，并保留 Git-backed 恢复边界。
