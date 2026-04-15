from __future__ import annotations

from pathlib import Path
from typing import Annotated

import typer

from polywiki.commands.ingest import find_project_root
from polywiki.config.agents_rules import load_agents_file
from polywiki.manifest import (
    ManifestCommandError,
    ManifestErrorEnvelope,
    build_cli_result,
    validate_batch_manifest,
    write_manifest_errors,
)


def manifest_command(
    batch_id: Annotated[
        str,
        typer.Argument(help="Preview batch UUID to validate."),
    ],
    json_mode: Annotated[
        bool,
        typer.Option(
            "--json",
            help="Emit a machine-readable JSON response.",
        ),
    ] = False,
) -> None:
    project_root = find_project_root(Path.cwd())
    try:
        agents_file = load_agents_file(project_root / "AGENTS.md")
        validated_batch = validate_batch_manifest(project_root, batch_id, agents_file)
    except ManifestCommandError as exc:
        maybe_write_manifest_errors(project_root, batch_id, exc)
        emit_error(exc, json_mode)
        raise typer.Exit(1) from exc

    result = build_cli_result(validated_batch)
    if json_mode:
        typer.echo(result.model_dump_json())
        return

    typer.echo(f"Manifest {result.status}: {result.manifest_path}")
    if result.warnings:
        typer.echo(f"Warnings: {len(result.warnings)}")


def maybe_write_manifest_errors(
    project_root: Path,
    batch_id: str,
    error: ManifestCommandError,
) -> None:
    batch_root = project_root / ".polywiki" / "preview" / batch_id
    if not batch_root.is_dir():
        return
    write_manifest_errors(batch_root / "manifest_errors.json", error)


def emit_error(error: ManifestCommandError, json_mode: bool) -> None:
    envelope = ManifestErrorEnvelope(
        error_code=error.error_code,
        message=error.message,
        details=error.details,
    )
    if json_mode:
        typer.echo(envelope.model_dump_json())
        return
    typer.echo(f"Error: {error.message}", err=True)
