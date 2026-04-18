# Harness Rules Checklist

本文件是 AI 每次行动前的动态检查入口。根据当前工作类型，读取对应的规则文件，并在回复中声明已遵守。

## 使用方式

在开始任何任务时，AI 必须在思考过程中完成以下步骤：

1. **识别工作流**：从下方表格匹配当前行为属于哪一类。
2. **读取规则**：先读 `rules/meta/*.md`，再读该工作流对应的职能规则文件；如果当前任务对应某个 roadmap phase，再补读 `rules/phases/<phase>.md`。
3. **声明合规**：在正式回复或计划前，明确声明“已读取并遵守相关规则”。
4. **评估影响**：根据 `meta/05-impact-assessment.md` 评估本次修改的影响范围；根据 `meta/01-identity.md` 确认当前目录属于工具仓库、实例仓库还是未知仓库。
5. **执行反馈**：完成后根据 `rules/review/*.md` 执行自审或请求独立审查。

---

## 工作流映射表

| 工作流 | 场景描述 | 必须读取的规则文件 |
|--------|----------|-------------------|
| **开发新功能** | 修改/新增源码、架构或行为逻辑 | `rules/meta/*.md`, `rules/dev/*.md`, `rules/test/*.md`, `rules/commit/*.md` |
| **修复 Bug** | 修复已有错误或回归 | `rules/meta/*.md`, `rules/dev/*.md`, `rules/test/*.md`, `rules/review/02-bug-root-cause.md` |
| **编写测试** | 新增/修改 `tests/` 或 `e2eTest/` | `rules/meta/*.md`, `rules/test/*.md`, `rules/dev/01-code-quality.md` |
| **E2E 验证** | 在 `e2eTestDemoEnv` 或实例流程中跑真实场景 | `rules/meta/*.md`, `rules/test/*.md`, `rules/ops/*.md` |
| **Commit / PR** | 执行 `git commit`, `git push`, 创建 PR | `rules/meta/*.md`, `rules/commit/*.md`, `rules/review/00-post-action.md` |
| **Lint / Format** | 运行格式化、类型检查、静态分析 | `rules/meta/*.md`, `rules/lint/*.md`, `rules/dev/*.md` |
| **文档编写** | 编写 `docs/`、`README.md`、`CLAUDE.md` 等 | `rules/meta/*.md`, `rules/docs/*.md`, `rules/review/00-post-action.md` |
| **规则修改** | 新增、删除、修改 `rules/` 下文件 | `rules/meta/*.md`, `rules/review/01-rule-audit.md`, `rules/docs/*.md` |
| **实例仓操作** | 操作 `raw/`、`wiki/`、`.polywiki/`、ingest 流程 | `rules/meta/*.md`, `rules/ops/*.md`, `rules/review/*.md` |

---

如果当前工作直接处理 `.planning/phases/<phase>/` 下的计划、summary、verification 或 phase-level 状态同步，还应补读 `rules/phases/README.md` 和匹配的 `rules/phases/<phase>.md`。

---

## 快速检查声明模板

AI 在开始工作前，应在内部思考中确认：

```text
[Harness Check]
- 工作流: <类型>
- 影响范围: <small|medium|large|critical>
- 已读规则:
  - meta/00-rule-of-rules.md
  - meta/01-identity.md
  - meta/05-impact-assessment.md
  - <对应工作流规则>
  - <如适用，rules/phases/<phase>.md>
- 反馈计划: <由谁执行后验检查>
```
