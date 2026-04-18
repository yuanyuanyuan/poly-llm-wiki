# PolyWiki Harness Rules

本目录存放 PolyWiki 项目所有 AI Harness 行动规则。规则是项目的永久资产，任何一次性的产出（代码、文档修改）都必须经过规则的约束和检验。

## 规则哲学

1. **前馈控制（Feedforward）**：在 AI 行动之前，明确读取并遵守相关规则。
2. **反馈机制（Feedback）**：在 AI 行动之后，由另一个独立的 AI（或独立的检查流程）对结果进行审查。
3. **规则固化（Solidification）**：每次犯错后，将经验沉淀为新的规则或修订现有规则。
4. **影响范围评估（Impact Assessment）**：任何修改都必须先评估影响范围，匹配相应的严谨度。

## 目录结构

```text
rules/
├── README.md
├── CHECKLIST.md
├── meta/
│   ├── 00-rule-of-rules.md
│   ├── 01-identity.md
│   ├── 02-safety.md
│   ├── 03-quality.md
│   ├── 04-feedback.md
│   └── 05-impact-assessment.md
├── dev/
│   ├── 00-pre-action.md
│   ├── 01-code-quality.md
│   ├── 02-architecture.md
│   └── 03-cli-contract.md
├── test/
│   ├── 00-test-strategy.md
│   ├── 01-e2e-rules.md
│   └── 02-production-data-e2e.md
├── commit/
│   ├── 00-git-hygiene.md
│   └── 01-conventional-commits.md
├── review/
│   ├── 00-post-action.md
│   ├── 01-rule-audit.md
│   └── 02-bug-root-cause.md
├── ops/
│   ├── 00-wiki-instance-safety.md
│   ├── 01-demo-env-safety.md
│   └── 02-secrets-handling.md
├── docs/
│   ├── 00-doc-hygiene.md
│   └── 01-migration-rules.md
├── lint/
│   └── 00-lint-strategy.md
└── phases/
    ├── README.md
    └── 07-rules-safety-model.md
```

职能目录当前包括 `rules/dev/`、`rules/test/`、`rules/commit/`、`rules/review/`、`rules/ops/`、`rules/docs/` 和 `rules/lint/`；阶段补充规则放在 `rules/phases/`，并与 `.planning/phases/` 保持命名映射。

## 加载顺序

1. 先读取 `rules/meta/*.md`。
2. 再按任务类型读取对应职能目录规则。
3. 如果当前 roadmap phase 有匹配文件，再补充读取 `rules/phases/<phase>.md`。
4. 如果更新了规则树，同时检查 `AGENTS.md`、`CLAUDE.md`、`rules/CHECKLIST.md` 和 `.planning/` 是否需要同步。

## 如何使用这些规则

每次进行工作前，AI 必须：

1. 在 `CHECKLIST.md` 中找到当前工作流对应的检查项。
2. 先读取 `rules/meta/*.md`，再读取对应职能目录下的规则文件；如果当前任务属于某个 roadmap phase，再额外读取 `rules/phases/<phase>.md`。
3. 执行工作，并保留最小、可验证的修改面。
4. 工作完成后，按 `review/` 规则进行自检；高风险任务请求独立审查。

> **核心原则**：产出物是一次性的，规则才是永久资产。任何 bug 的修复都要追问：这是偶发错误，还是规则缺陷？如果是规则缺陷，必须同时修改规则。
