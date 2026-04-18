from __future__ import annotations

from pathlib import Path
from typing import Annotated

import typer

from polywiki.apply.service import abort_batch
from polywiki.commands.common import emit_error, emit_json, resolve_project_root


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
    try:
        project_root = resolve_project_root()
        result = abort_batch(project_root, batch_id)
    except Exception as exc:
        emit_error(exc, json_mode, default_code="abort_failed")
        raise typer.Exit(1) from exc

    if json_mode:
        emit_json(result)
        return

    typer.echo(f"Aborted batch {result.batch_id}")
