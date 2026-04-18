# Docs Rule: Migration Rules

## Canonical Paths

- 文档迁移后必须明确 canonical 路径，例如 `docs/design/`。
- 旧路径若仍需保留，只能作为 deprecated redirect，而不能继续充当长期规范入口。
- 新的文档引用应直接指向 canonical 路径，而不是继续复制 legacy 路径。

## Redirect Policy

- 若保留 redirect，必须明确标注 deprecated redirect。
- 迁移完成后，应同步更新运行时文档、规则索引和关键设计文档中的旧路径引用。
