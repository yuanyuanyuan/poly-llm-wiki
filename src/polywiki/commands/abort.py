from __future__ import annotations

from pathlib import Path
from typing import Annotated

import typer

from polywiki.apply.service import ApplyCommandError, abort_batch
from polywiki.commands.ingest import find_project_root
from polywiki.config.models import ErrorEnvelope


def abort_command(
    batch_id: Annotated[
        str,
        typer.Argument(help="Preview batch UUID to discard."),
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
        result = abort_batch(project_root, batch_id)
    except ApplyCommandError as exc:
        error = ErrorEnvelope(error_code=exc.error_code, message=exc.message)
        if json_mode:
            typer.echo(error.model_dump_json())
        else:
            typer.echo(f"Error: {error.message}", err=True)
        raise typer.Exit(1) from exc

    if json_mode:
        typer.echo(result.model_dump_json())
        return

    typer.echo(f"Aborted batch {result.batch_id}")
