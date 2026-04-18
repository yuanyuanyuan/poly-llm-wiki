# Test Rule: Production Data E2E

## Dogfooding Boundary

- `dogfooding` 只能发生在明确识别出的 PolyWiki 实例仓库中，而不是源码仓库。
- 任何针对 `PolyWiki 实例仓库` 的真实内容验证，都必须先获得用户 `显式确认`。
- 若验证会触碰 `raw/`、`.polywiki/` 或 `wiki/`，必须先说明写入/清理边界。

## Minimum Safety

- 优先使用只读检查、manifest/diff 审阅和可回滚动作。
- 没有明确确认时，不对真实实例仓做批量 ingest、confirm 或清理动作。
