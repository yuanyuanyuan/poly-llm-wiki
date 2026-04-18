# Lint Rule: Strategy

## Scope

- lint 工作流覆盖 `format`、`type check`、静态分析和 `dead code` 检查。
- lint 关注的是确定性质量信号，不应借机触发大范围重构。

## Execution

- 先运行最接近改动面的 lint / type check，再按需要扩大范围。
- 若 lint 暴露历史遗留问题，只修复当前任务直接引入或阻断验证的问题。
- 任何自动 format 都应确认不会把无关文件一起纳入修改面。
