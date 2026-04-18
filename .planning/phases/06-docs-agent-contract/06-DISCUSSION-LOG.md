# Phase 6: 文档入口与代理契约 - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in `06-CONTEXT.md` — this log preserves the alternatives considered.

**Date:** 2026-04-18
**Phase:** 06-docs-agent-contract
**Areas discussed:** 文档入口划分、`AGENTS.md` 契约边界、docs 迁移策略、与后续阶段的边界

---

## 文档入口划分

| Option | Description | Selected |
|--------|-------------|----------|
| `CLAUDE.md` 只放链接 | 最薄入口，依赖其他文件补足上下文 | |
| `CLAUDE.md` 做详细上下文手册 | 一次阅读即可理解项目边界、目录、工作流与安全不变量 | ✓ |
| `CLAUDE.md` 与 `AGENTS.md` 写成镜像副本 | 两个入口内容相同，维护简单但重复严重 | |

**User's choice:** 自动默认选择“`CLAUDE.md` 做详细上下文手册”
**Notes:** 设计文档已明确 `CLAUDE.md` 定位为“项目上下文 + Harness 使用手册”，因此采用详细入口而不是链接页。

---

## `AGENTS.md` 契约边界

| Option | Description | Selected |
|--------|-------------|----------|
| 彻底重写现有 `AGENTS.md` | 只保留新 Harness 文案，放弃旧约束 | |
| 增量重构现有 `AGENTS.md` | 保留 RTK、Agent Reach、PolyWiki Context、GSD Workflow，并增加契约结构 | ✓ |
| 把所有内容都搬到 `CLAUDE.md` | `AGENTS.md` 只保留一句跳转 | |

**User's choice:** 自动默认选择“增量重构现有 `AGENTS.md`”
**Notes:** 当前 `AGENTS.md` 已含高价值运行时规则，直接丢弃会造成行为回退；Phase 6 应以“保留 + 结构化重组”为主。

---

## docs 迁移策略

| Option | Description | Selected |
|--------|-------------|----------|
| 保留 `docs/polywiki-design/` 作为长期路径 | 最少迁移，但继续保留 legacy 命名 | |
| 统一迁移到 `docs/design/` | 与设计文档目标结构一致，后续更清晰 | ✓ |
| 同时保留两个目录长期并存 | 兼容旧链接，但会制造双轨真相 | |

**User's choice:** 自动默认选择“统一迁移到 `docs/design/`”
**Notes:** 设计文档和盲点文档都把 `docs/design/` 视作规范目标路径，因此 Phase 6 应收敛而不是长期并存。

---

## 与后续阶段的边界

| Option | Description | Selected |
|--------|-------------|----------|
| Phase 6 顺手把 `rules/` 和 `scripts/harness/` 全做完 | 一次性完成，但会跨阶段扩 scope | |
| Phase 6 只处理入口与契约，规则 / 脚本分别留给 Phase 7 / 8 | 保持 roadmap 边界清晰 | ✓ |
| Phase 6 完全不碰任何规则引用 | 边界最严格，但可能留下悬空引用 | |

**User's choice:** 自动默认选择“只处理入口与契约，规则 / 脚本分别留给后续阶段”
**Notes:** 为避免悬空强依赖，允许在必要时创建最小锚点或调整为非阻断引用，但完整规则与脚本实现仍属于后续阶段。

---

## the agent's Discretion

- `CLAUDE.md` / `AGENTS.md` 的精确章节顺序
- docs 导航页的命名与版式
- 是否创建最小锚点文件来避免未来规则引用悬空

## Deferred Ideas

- 完整 `rules/` 树扩写
- `scripts/harness/` 脚本实现
- 规则索引自动化与语义测试
