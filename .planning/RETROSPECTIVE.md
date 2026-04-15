# 项目复盘

*一个在每个里程碑后持续更新的文档，用来把经验前馈到后续规划。*

## 里程碑：v1.0 — MVP

**Shipped:** 2026-04-15
**Phases:** 5 | **Plans:** 14 | **Sessions:** 1

### 做成了什么

- 搭建了 `polywiki` CLI 骨架、初始化向导和规则/模板体系。
- 建立了原始笔记到不可变预览批次与 `manifest.json` 的编译管道。
- 完成了 `manifest`、`diff`、`confirm`、`abort` 的安全审核/应用闭环。
- 加固了稳定 JSON 协议、清理工具、并发预览行为和源码安装演示。
- 回填了正式验证报告并使 v1.0 里程碑审计通过。

### 哪些做法有效

- 把阶段拆成小计划并用 `SUMMARY.md` 留痕，使回溯验证和归档都更容易。
- 通过共享模型和服务边界把 CLI 保持成薄编排层，降低了后续命令扩展成本。
- 用现有测试和 demo 作为回填验证证据，避免重复实现历史行为。

### 哪些地方低效

- 里程碑完成前才发现缺失正式 `VERIFICATION.md`，导致额外增加了一个审计闭环阶段。
- 规划文档中文化后，部分 `gsd-tools` 对 `ROADMAP.md` 的解析失效，归档时需要手工补位。

### 建立的模式

- 预览批次与 `manifest.json` 共享同一提案数据模型。
- Git 作为 `confirm` / `abort` 的原子性与回滚边界。
- 阶段本地验证报告 + 里程碑级审计，作为正式完结的双层证据结构。

### 关键教训

1. 阶段完成时同步产出验证文档，比在里程碑末尾集中回填更省成本。
2. 让 CLI 成为服务层的薄壳，可以显著降低 JSON 协议和错误处理标准化的代价。
3. 若计划工具依赖固定文档格式，文档本地化需要同步考虑工具兼容性。

### 成本观察

- Model mix: 未单独跟踪；当前工作区使用 `balanced` profile
- Sessions: 1
- Notable: 在同一工作日内完成了从 v1.0 交付到正式审计闭环的全流程

---

## Cross-Milestone Trends

### Process Evolution

| Milestone | Sessions | Phases | Key Change |
|-----------|----------|--------|------------|
| v1.0 | 1 | 5 | 建立了阶段总结、阶段验证和里程碑审计的完整闭环 |

### Cumulative Quality

| Milestone | Tests | Coverage | Zero-Dep Additions |
|-----------|-------|----------|-------------------|
| v1.0 | 46 passed | 未单独量化 | 核心功能保持 Python 标准库 + 轻量 CLI 依赖 |

### Top Lessons (Verified Across Milestones)

1. 及时补齐验证产物，可以显著降低里程碑收尾成本。
2. 把产品合同固定在清晰的文件协议中，有利于 AI CLI 与人工协作。
