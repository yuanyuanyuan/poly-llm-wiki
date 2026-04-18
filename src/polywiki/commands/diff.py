from __future__ import annotations

from pathlib import Path
from typing import Annotated

import typer

from polywiki.apply import build_diff_report, render_diff_text
from polywiki.commands.common import emit_error, emit_json, load_project_agents, resolve_project_root
from polywiki.manifest import validate_batch_manifest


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
    try:
        project_root = resolve_project_root()
        agents_file = load_project_agents(project_root)
        validated_batch = validate_batch_manifest(project_root, batch_id, agents_file)
        report = build_diff_report(validated_batch, project_root)
    except Exception as exc:
        emit_error(exc, json_mode, default_code="diff_failed")
        raise typer.Exit(1) from exc

    if json_mode:
        emit_json(report)
        return

    typer.echo(render_diff_text(report), nl=False)
