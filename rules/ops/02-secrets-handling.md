# Ops Rule: Secrets Handling

## Level 1

- `Level 1`：`raw/` 和 `wiki/` 的正常 CLI 读取，属于常规产品工作流的一部分。
- 即使是 Level 1，也不默认允许向仓库外部复制整批内容。

## Level 2

- `Level 2`：`sensitive/` 或任何可能包含 API key、隐私、账号信息的目录。
- 读取前必须双重确认，并说明为什么当前任务需要访问这些内容。

## Level 3

- `Level 3`：禁止主动把实例内容发送到第三方 `pastebin`、`gist` 或 `external debugging services`。
- 若确实需要向外部系统发送片段，必须先获得明确批准，并最小化暴露范围。
- `.env`、tokens、cookies、凭据和个人敏感数据默认不应离开本地工作目录。
