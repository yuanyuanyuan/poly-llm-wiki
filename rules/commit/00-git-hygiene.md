# Commit Rule: Git Hygiene

## Atomic Scope

- 提交应尽量原子化：一个 commit 只表达一个清晰目的。
- 提交前确认 staged 文件都与当前任务直接相关。
- 不把临时文件、调试残留、无关格式化或用户数据一起带入提交面。

## Clean Verification

- 提交前先做最接近改动面的验证。
- 若有已知失败项与当前任务无关，在交付说明里明确指出，而不是悄悄忽略。
