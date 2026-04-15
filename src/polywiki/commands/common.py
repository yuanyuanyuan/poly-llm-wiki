from __future__ import annotations

from pathlib import Path

import typer
from pydantic import BaseModel

from polywiki.config.agents_rules import AgentsFile, load_agents_file
from polywiki.config.models import ErrorEnvelope


def emit_json(payload: BaseModel) -> None:
    typer.echo(payload.model_dump_json(exclude_none=True))


def emit_human_error(message: str) -> None:
    typer.echo(f"Error: {message}", err=True)


def build_error_envelope(
    exc: Exception,
    default_code: str,
) -> ErrorEnvelope:
    details = getattr(exc, "details", None) or None
    return ErrorEnvelope(
        error_code=getattr(exc, "error_code", default_code),
        message=getattr(exc, "message", str(exc)),
        details=details,
    )


def emit_error(
    exc: Exception,
    json_mode: bool,
    *,
    default_code: str,
) -> None:
    envelope = build_error_envelope(exc, default_code)
    if json_mode:
        emit_json(envelope)
        return
    emit_human_error(envelope.message)


def resolve_project_root(source_target: Path | None = None) -> Path:
    search_roots = [Path.cwd().resolve()]
    if source_target is not None:
        search_roots.append(source_target.resolve())

    for root in search_roots:
        for candidate in (root, *root.parents):
            if is_project_root(candidate):
                return candidate
    raise FileNotFoundError(
        "Could not find a PolyWiki project root containing AGENTS.md and .polywiki/preview."
    )


def load_project_agents(project_root: Path) -> AgentsFile:
    return load_agents_file(project_root / "AGENTS.md")


def is_project_root(path: Path) -> bool:
    return (
        (path / "AGENTS.md").is_file()
        and (path / ".polywiki" / "preview").is_dir()
        and (path / "wiki").is_dir()
    )
