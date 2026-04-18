# Phase Rules

本目录存放与 `.planning/phases/` 中具体阶段一一映射的补充规则。

Phase 规则不会替代 `rules/meta/*.md` 或职能目录规则；它们只在某个 roadmap 阶段工作时提供额外约束，帮助 `.planning/` 产物、运行时文档和规则资产保持一致。

## Naming

- 文件名使用 `<phase-dir>.md`，其中 `<phase-dir>` 必须与 `.planning/phases/<phase-dir>/` 目录名完全一致。
- 例如：`.planning/phases/07-rules-safety-model/` 对应 `rules/phases/07-rules-safety-model.md`。
- 如果某个阶段还没有对应的 `rules/phases/<phase>.md`，继续使用 `rules/meta/*.md` 和相关职能目录规则，不把缺失的 phase rule 当作阻塞条件。

## Loading Order

1. 先读 `rules/meta/*.md`。
2. 再按任务类型读取 `rules/dev/*.md`、`rules/test/*.md`、`rules/commit/*.md`、`rules/review/*.md`、`rules/ops/*.md`、`rules/docs/*.md`、`rules/lint/*.md` 中匹配的目录。
3. 如果当前 roadmap phase 有匹配文件，再额外读取 `rules/phases/<phase>.md`。
4. 如果 phase rule 与通用规则冲突，优先采用更具体的 phase rule；若仍不确定，回到 `rules/meta/00-rule-of-rules.md` 的仲裁原则。
