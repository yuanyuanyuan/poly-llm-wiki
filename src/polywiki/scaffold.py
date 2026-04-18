from pathlib import Path

from polywiki.config.agents_rules import AgentsFile, build_agents_file, render_agents_file
from polywiki.config.models import RuntimeSettings, ScaffoldResult, relative_paths


SCAFFOLD_DIRECTORIES = (
    "raw",
    "wiki",
    ".polywiki/preview",
    "schema/templates",
)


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

    return ScaffoldResult(
        project_root=str(project_root),
        created_paths=relative_paths(project_root, created),
    )
