# Phase Rule: 07 Rules Safety Model

## Applies When

- 当前任务属于 `.planning/phases/07-rules-safety-model/`。
- 当前修改涉及 `rules/`、`AGENTS.md`、`CLAUDE.md`、`rules/README.md`、`rules/CHECKLIST.md` 或 Harness 设计文档。
- 当前目标是把规则树、运行时加载协议和 `.planning/` 状态同步到同一个现实版本。

## Required Checks

- 新增、删除、重命名规则文件时，必须同步更新 `rules/README.md` 和 `rules/CHECKLIST.md`。
- `AGENTS.md` 和 `CLAUDE.md` 必须保持相同的加载顺序：先 `rules/meta/*.md`，再职能目录规则，最后在存在时加载 `rules/phases/<phase>.md`。
- 影响评估的 canonical 路径必须是 `rules/meta/05-impact-assessment.md`。
- 本阶段完成时，必须同步回填 `.planning/phases/07-rules-safety-model/*SUMMARY.md`、`.planning/phases/07-rules-safety-model/07-VERIFICATION.md`、`.planning/ROADMAP.md`、`.planning/REQUIREMENTS.md`、`.planning/STATE.md` 和 `.planning/PROJECT.md`。
- 不得削弱 PolyWiki 的核心安全不变量：`wiki/` 写入需要显式确认，并保留 Git-backed recovery 边界。

## Deferred to Phase 8

- `scripts/harness/` 的实际实现。
- `check-commit.py`、`check-rules.py`、`run.py` 和 `install-hooks.py`。
- hook 安装、preflight 自动化和规则 doctest / 语义回归。
