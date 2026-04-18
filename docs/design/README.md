# PolyWiki Design Docs

`docs/design/` 是 PolyWiki 设计文档的规范根目录。所有新的设计导航、代理上下文和规则引用都应链接到这里，而不是继续把 `docs/polywiki-design/` 当作长期入口。

## 内容结构

- `archive/`：历史设计稿、重构稿与早期产品叙述，入口见 `docs/design/archive/README.md`
- `docs/LLM-wiki/`：LLM Wiki 参考资料与外部研究整理

## 迁移说明

- 原 `docs/polywiki-design/` 已移除，不再保留 redirect 入口
- 若需补充新的设计文档，请直接写入 `docs/design/` 或其子目录
- 若有仓库内文档仍引用旧路径，应在后续修改中改为 `docs/design/`
