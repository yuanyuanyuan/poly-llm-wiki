# Ops Rule: Wiki Instance Safety

## Instance Boundary

- 识别到 `.polywiki/`、`raw/`、`wiki/` 时，优先按实例仓规则处理，而不是按工具仓开发任务处理。
- 对实例仓的 ingest / review 流程，优先通过 `manifest`、`diff`、`confirm` 理解和控制改动。
- 没有明确确认前，不直接改写 `wiki/` 或清理 `.polywiki/` 批次。

## Human Review First

- `raw/` 是输入区，`wiki/` 是规范知识区，二者都可能承载用户真实工作成果。
- 对实例仓的写入、删除、移动、Git 操作都必须先说明影响并获得 `显式确认`。
