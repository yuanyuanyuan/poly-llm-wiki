from pathlib import Path

import yaml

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
        agents_path.write_text(
            _starter_agents_yaml(project_name, settings),
            encoding="utf-8",
        )
        created.append(agents_path)

    return ScaffoldResult(
        project_root=str(project_root),
        created_paths=relative_paths(project_root, created),
    )


def _starter_agents_yaml(project_name: str, settings: RuntimeSettings) -> str:
    data = {
        "version": settings.version or "0.1",
        "project": settings.project
        or {
            "name": project_name,
            "domain": "other",
            "ingest_types": ["meeting", "decision", "note"],
        },
        "link_style": settings.link_style or "wikilink",
        "owner_inference": settings.owner_inference or False,
        "auto_summary": settings.auto_summary or False,
        "actions_file": settings.actions_file or False,
        "templates": settings.templates or {},
        "constraints": settings.constraints or {"banned_terms": []},
    }
    data["project"]["name"] = project_name
    return yaml.safe_dump(data, sort_keys=False, allow_unicode=True)
