from __future__ import annotations

from pathlib import Path
from typing import Annotated

import typer

from polywiki.commands.common import emit_error, emit_json, load_project_agents, resolve_project_root
from polywiki.config.agents_rules import AgentsFile
from polywiki.ingest.discovery import discover_raw_sources
from polywiki.ingest.models import PreviewBatchResult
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
        project_root = resolve_project_root(source_target)
        agents_file = load_project_agents(project_root)
        result = run_ingest(project_root, source_target, agents_file)
    except Exception as exc:
        emit_error(exc, json_mode, default_code="ingest_failed")
        raise typer.Exit(1) from exc

    if json_mode:
        emit_json(result)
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
