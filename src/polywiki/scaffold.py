from pathlib import Path

from polywiki.config.agents_rules import AgentsFile, build_agents_file, render_agents_file
from polywiki.config.models import RuntimeSettings, ScaffoldResult, relative_paths


SCAFFOLD_DIRECTORIES = (
    "raw",
    "raw/feedback",
    "wiki",
    ".polywiki/preview",
    "schema/templates",
    ".claude/skills",
)

CAPTURE_FEEDBACK_SKILL = """\
---
name: capture-feedback
description: Capture user feedback, bugs, or feature requests during AI CLI conversations and record them into the PolyWiki feedback system.
---

# Capture Feedback — 问题与需求记录

## 触发条件

当用户在对话中出现以下任一情况时，使用此技能：

1. **报告问题/Bug**: "有个bug"、"出错了"、"不正常"、"报错"、"崩溃" 等
2. **提出功能需求**: "希望能..."、"能不能增加..."、"建议做..."、"想要..." 等
3. **表达困惑**: "不太明白..."、"为什么..."、"怎么用..."、"文档没说..." 等
4. **主动要求记录**: "记录一下"、"记下来"、"提个issue"、"加入backlog" 等

## 记录流程

### 1. 询问确认（被动触发时）

如果用户没有明确要求记录，先礼貌询问：

> "需要浮浮酱把这个问题/需求记录到 feedback 中吗？"

### 2. 收集信息

确认记录后，从对话上下文中提取以下信息：

| 字段 | 说明 | 可选 |
|------|------|------|
| type | `bug`, `feature`, `question`, `improvement`, `other` | 必填 |
| title | 一句话概括（50字以内） | 必填 |
| description | 详细描述 | 必填 |
| context | 触发场景或对话上下文 | 可选 |
| priority | `p0-critical`, `p1-high`, `p2-medium`, `p3-low` | 可选，默认 p2 |

### 3. 写入文件

在 `raw/feedback/` 目录下创建 Markdown 文件：

**文件名格式**: `YYYY-MM-DD-{type}-{kebab-title}.md`

- `{type}`: bug, feature, question, improvement, other
- `{kebab-title}`: 标题转小写，空格和标点替换为 `-`，限制 30 字符

**内容模板**:
```markdown
---
type: {type}
status: open
priority: {priority}
source: ai-conversation
created: {ISO8601}
---

# {title}

## 描述
{description}

## 上下文
{context}

## 备注
- 记录人: AI Assistant
- 相关文件: （如有，列出涉及的具体文件路径）
```

**文件名冲突处理**: 如果文件已存在，在末尾追加 `-N`（如 `-1`, `-2`）。

### 4. 告知用户

记录完成后告知用户：

> "已记录到 `raw/feedback/YYYY-MM-DD-{type}-{title}.md`，后续可通过 `polywiki ingest` 整理到 wiki 中。"

## 约束与注意事项

- **未经用户确认，不要自动记录敏感信息**（密码、API key、个人隐私等）
- **不要覆盖已有文件**（文件名冲突时加序号）
- **只记录当前对话中用户提出的问题**，不要追溯历史会话
- **优先记录可操作的反馈**，过于模糊的建议可以询问用户补充细节后再记录
- **尊重用户隐私**，如果用户说"不要记"或"算了"，立即停止记录流程

## 与 PolyWiki 工作流的集成

记录的 feedback 文件位于 `raw/feedback/`，属于 PolyWiki 的标准 raw 素材。
用户可以：

1. 运行 `polywiki ingest` 将 feedback 纳入预览和 wiki
2. 在 `confirm` 前审阅 diff，决定哪些 feedback 进入规范 wiki
3. 定期整理 feedback，将已解决的标记为 `status: closed`
"""


def create_project_scaffold(
    project_root: Path,
    project_name: str,
    settings: RuntimeSettings | None = None,
    agents_file: AgentsFile | None = None,
) -> ScaffoldResult:
    project_root = project_root.resolve()
    settings = settings or RuntimeSettings()
    created: list[Path] = []

    project_root.mkdir(parents=True, exist_ok=True)
    created.append(project_root)

    for directory in SCAFFOLD_DIRECTORIES:
        path = project_root / directory
        path.mkdir(parents=True, exist_ok=True)
        created.append(path)

    agents_path = project_root / "AGENTS.md"
    if not agents_path.exists():
        resolved_agents_file = agents_file or build_agents_file(project_name, settings)
        agents_path.write_text(
            render_agents_file(resolved_agents_file),
            encoding="utf-8",
        )
        created.append(agents_path)

    skill_path = project_root / ".claude" / "skills" / "capture-feedback.md"
    if not skill_path.exists():
        skill_path.write_text(CAPTURE_FEEDBACK_SKILL, encoding="utf-8")
        created.append(skill_path)

    return ScaffoldResult(
        project_root=str(project_root),
        created_paths=relative_paths(project_root, created),
    )
