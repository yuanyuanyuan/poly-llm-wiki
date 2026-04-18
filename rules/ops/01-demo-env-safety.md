# Ops Rule: Demo Environment Safety

## e2eTestDemoEnv Reset Rules

- `e2eTestDemoEnv/` 是可重置的演示/验证环境，不等同于真实实例仓。
- 即使在 demo 环境里重置数据，也要先确认不会误伤共享样例或正在使用的测试资产。
- 重置前说明会删除或覆盖哪些文件；重置后说明如何恢复到基线。
