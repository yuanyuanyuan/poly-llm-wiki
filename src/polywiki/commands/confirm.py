from __future__ import annotations

from pathlib import Path
from typing import Annotated

import typer

from polywiki.apply.service import confirm_batch
from polywiki.commands.common import emit_error, emit_json, load_project_agents, resolve_project_root


def confirm_command(
    batch_id: Annotated[
        str,
        typer.Argument(help="Preview batch UUID to confirm."),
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
        result = confirm_batch(project_root, batch_id, agents_file)
    except Exception as exc:
        emit_error(exc, json_mode, default_code="confirm_failed")
        raise typer.Exit(1) from exc

    if json_mode:
        emit_json(result)
        return

    typer.echo(f"Applied batch {result.batch_id} in commit {result.commit_hash}")
