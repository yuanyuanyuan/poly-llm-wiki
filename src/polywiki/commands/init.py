from pathlib import Path
from typing import Annotated

import typer

from polywiki.config.agents_rules import (
    ALLOWED_INGEST_TYPES,
    build_agents_file,
)
from polywiki.config.loader import load_global_defaults
from polywiki.config.models import ErrorEnvelope, RuntimeSettings, relative_paths
from polywiki.scaffold import create_project_scaffold
from polywiki.templates.registry import seed_project_templates


DOMAIN_CHOICES = ("product", "research", "personal", "engineering", "other")
LINK_STYLE_CHOICES = ("wikilink", "markdown")


def init_command(
    project: Annotated[str, typer.Argument(help="Project name to initialize.")],
    json_mode: Annotated[
        bool,
        typer.Option(
            "--json",
            help="Emit a machine-readable JSON response.",
        ),
    ] = False,
) -> None:
    try:
        project_root = Path.cwd() / project
        global_root = Path.home() / ".polywiki" / "global"
        settings = load_global_defaults(global_root)
        agents_file = (
            build_agents_file(project, settings)
            if json_mode
            else _run_init_wizard(project, settings)
        )
        result = create_project_scaffold(
            project_root,
            project,
            settings,
            agents_file=agents_file,
        )
        copied_templates = seed_project_templates(project_root, global_root)
        result = result.model_copy(
            update={
                "created_paths": result.created_paths
                + relative_paths(project_root, copied_templates),
            },
        )
    except Exception as exc:
        error = ErrorEnvelope(
            error_code="init_failed",
            message=str(exc),
        )
        if json_mode:
            typer.echo(error.model_dump_json())
        else:
            typer.echo(f"Error: {error.message}", err=True)
        raise typer.Exit(1) from exc

    if json_mode:
        typer.echo(result.model_dump_json())
        return

    typer.echo(f"Initialized PolyWiki project at {result.project_root}")


def _run_init_wizard(project_name: str, settings: RuntimeSettings):
    project_defaults = settings.project or {}
    constraints_defaults = settings.constraints or {}

    resolved_project_name = typer.prompt("项目名称是什么？", default=project_name)
    domain = _prompt_choice(
        "这个项目的主要领域是什么？",
        project_defaults.get("domain", "other"),
        DOMAIN_CHOICES,
    )
    ingest_types = _prompt_multi_choice(
        "你最常摄入的文档类型有哪些？（逗号分隔）",
        project_defaults.get("ingest_types", ["meeting", "decision", "note"]),
        ALLOWED_INGEST_TYPES,
    )
    link_style = _prompt_choice(
        "你偏好的 Wiki 链接风格是什么？",
        settings.link_style or "wikilink",
        LINK_STYLE_CHOICES,
    )
    owner_inference = typer.confirm(
        '你是否希望 Agent 从 "— Alice" 这样的签名行推断文档所有者？',
        default=bool(settings.owner_inference),
    )
    auto_summary = typer.confirm(
        "你是否希望会议笔记自动总结为最多 3 个要点？",
        default=bool(settings.auto_summary),
    )
    actions_file = typer.confirm(
        "你是否希望行动项被汇总到一个专门的 `actions.md` 文件中？",
        default=bool(settings.actions_file),
    )
    banned_terms = _prompt_csv(
        "是否有任何禁止进入 Wiki 的术语或概念？（多个用逗号分隔，留空表示无）",
        constraints_defaults.get("banned_terms", []),
    )

    return build_agents_file(
        resolved_project_name,
        settings,
        domain=domain,
        ingest_types=ingest_types,
        link_style=link_style,
        owner_inference=owner_inference,
        auto_summary=auto_summary,
        actions_file=actions_file,
        banned_terms=banned_terms,
    )


def _prompt_choice(
    prompt: str,
    default: str,
    choices: tuple[str, ...],
) -> str:
    response = typer.prompt(
        f"{prompt} ({' / '.join(choices)})",
        default=default,
    ).strip()
    if response not in choices:
        allowed = ", ".join(choices)
        raise ValueError(f"Invalid choice '{response}'. Expected one of: {allowed}")
    return response


def _prompt_multi_choice(
    prompt: str,
    default: list[str],
    choices: tuple[str, ...],
) -> list[str]:
    response = typer.prompt(prompt, default=", ".join(default))
    values = _prompt_csv(response)
    if not values:
        return default
    unknown = [value for value in values if value not in choices]
    if unknown:
        allowed = ", ".join(choices)
        raise ValueError(
            f"Invalid ingest type(s): {', '.join(unknown)}. Expected: {allowed}",
        )
    ordered: list[str] = []
    for value in values:
        if value not in ordered:
            ordered.append(value)
    return ordered


def _prompt_csv(prompt: str, default: list[str] | None = None) -> list[str]:
    if isinstance(prompt, str) and default is not None:
        response = typer.prompt(prompt, default=", ".join(default))
    else:
        response = prompt
    return [item.strip() for item in response.split(",") if item.strip()]
