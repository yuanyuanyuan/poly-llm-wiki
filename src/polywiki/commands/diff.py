from __future__ import annotations

from pathlib import Path
from typing import Annotated

import typer

from polywiki.apply import build_diff_report, render_diff_text
from polywiki.commands.ingest import find_project_root
from polywiki.config.agents_rules import load_agents_file
from polywiki.manifest import ManifestCommandError, ManifestErrorEnvelope, validate_batch_manifest


def diff_command(
    batch_id: Annotated[
        str,
        typer.Argument(help="Preview batch UUID to diff."),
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
        report = build_diff_report(validated_batch, project_root)
    except ManifestCommandError as exc:
        envelope = ManifestErrorEnvelope(
            error_code=exc.error_code,
            message=exc.message,
            details=exc.details,
        )
        if json_mode:
            typer.echo(envelope.model_dump_json())
        else:
            typer.echo(f"Error: {exc.message}", err=True)
        raise typer.Exit(1) from exc

    if json_mode:
        typer.echo(report.model_dump_json())
        return

    typer.echo(render_diff_text(report), nl=False)
