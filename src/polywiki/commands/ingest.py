from __future__ import annotations

from pathlib import Path
from typing import Annotated

import typer

from polywiki.config.agents_rules import AgentsFile, load_agents_file
from polywiki.config.models import ErrorEnvelope
from polywiki.ingest.discovery import discover_raw_sources
from polywiki.ingest.models import EmptyRawError, PreviewBatchResult
from polywiki.ingest.preview import build_page_proposal, compile_preview_batch
from polywiki.ingest.suggestions import suggest_template


def ingest_command(
    path: Annotated[
        str,
        typer.Argument(help="Path to a raw file or directory to compile."),
    ],
    json_mode: Annotated[
        bool,
        typer.Option(
            "--json",
            help="Emit a machine-readable JSON response.",
        ),
    ] = False,
) -> None:
    try:
        source_target = resolve_input_path(path)
        project_root = find_project_root(Path.cwd(), source_target)
        agents_file = load_agents_file(project_root / "AGENTS.md")
        result = run_ingest(project_root, source_target, agents_file)
    except EmptyRawError as exc:
        emit_error(
            ErrorEnvelope(error_code=exc.error_code, message=exc.message),
            json_mode,
        )
        raise typer.Exit(1) from exc
    except Exception as exc:
        emit_error(
            ErrorEnvelope(
                error_code=getattr(exc, "error_code", "ingest_failed"),
                message=getattr(exc, "message", str(exc)),
            ),
            json_mode,
        )
        raise typer.Exit(1) from exc

    if json_mode:
        typer.echo(result.model_dump_json())
        return

    typer.echo(f"Preview batch {result.batch_id} ready.")
    typer.echo(f"Preview: {result.preview_path}")
    typer.echo(f"Manifest: {result.manifest_path}")
    typer.echo(f"Pages proposed: {result.files_proposed}")
    if result.warnings:
        typer.echo(f"Warnings: {len(result.warnings)}")


def run_ingest(
    project_root: Path,
    source_target: Path,
    agents_file: AgentsFile,
) -> PreviewBatchResult:
    proposals = [
        build_page_proposal(
            project_root,
            source,
            suggest_template(source, agents_file),
            agents_file,
        )
        for source in discover_raw_sources(source_target)
    ]
    return compile_preview_batch(project_root, source_target, proposals)


def resolve_input_path(raw_path: str) -> Path:
    path = Path(raw_path).expanduser()
    if not path.is_absolute():
        path = (Path.cwd() / path).resolve()
    return path


def find_project_root(start: Path, source_target: Path | None = None) -> Path:
    search_roots = [start.resolve()]
    if source_target is not None:
        search_roots.append(source_target.resolve())

    for root in search_roots:
        for candidate in (root, *root.parents):
            if is_project_root(candidate):
                return candidate
    raise FileNotFoundError(
        "Could not find a PolyWiki project root containing AGENTS.md and .polywiki/preview."
    )


def is_project_root(path: Path) -> bool:
    return (
        (path / "AGENTS.md").is_file()
        and (path / ".polywiki" / "preview").is_dir()
        and (path / "wiki").is_dir()
    )


def emit_error(error: ErrorEnvelope, json_mode: bool) -> None:
    if json_mode:
        typer.echo(error.model_dump_json())
        return
    typer.echo(f"Error: {error.message}", err=True)
