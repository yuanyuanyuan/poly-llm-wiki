from __future__ import annotations

from pathlib import Path
from typing import Annotated

import typer

from polywiki.commands.common import emit_error, emit_json, load_project_agents, resolve_project_root
from polywiki.manifest import (
    ManifestCommandError,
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
    try:
        project_root = resolve_project_root()
        agents_file = load_project_agents(project_root)
        validated_batch = validate_batch_manifest(project_root, batch_id, agents_file)
    except ManifestCommandError as exc:
        project_root = project_root if "project_root" in locals() else resolve_project_root_or_none()
        maybe_write_manifest_errors(project_root, batch_id, exc)
        emit_error(exc, json_mode, default_code="manifest_failed")
        raise typer.Exit(1) from exc
    except Exception as exc:
        emit_error(exc, json_mode, default_code="manifest_failed")
        raise typer.Exit(1) from exc

    result = build_cli_result(validated_batch)
    if json_mode:
        emit_json(result)
        return

    typer.echo(f"Manifest {result.status}: {result.manifest_path}")
    if result.warnings:
        typer.echo(f"Warnings: {len(result.warnings)}")


def maybe_write_manifest_errors(
    project_root: Path | None,
    batch_id: str,
    error: ManifestCommandError,
) -> None:
    if project_root is None:
        return
    batch_root = project_root / ".polywiki" / "preview" / batch_id
    if not batch_root.is_dir():
        return
    write_manifest_errors(batch_root / "manifest_errors.json", error)


def resolve_project_root_or_none() -> Path | None:
    try:
        return resolve_project_root()
    except Exception:
        return None
