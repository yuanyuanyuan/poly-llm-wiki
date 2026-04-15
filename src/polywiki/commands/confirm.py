from __future__ import annotations

from pathlib import Path
from typing import Annotated

import typer

from polywiki.apply.service import ApplyCommandError, confirm_batch
from polywiki.commands.ingest import find_project_root
from polywiki.config.agents_rules import load_agents_file
from polywiki.config.models import ErrorEnvelope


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
    project_root = find_project_root(Path.cwd())
    try:
        agents_file = load_agents_file(project_root / "AGENTS.md")
        result = confirm_batch(project_root, batch_id, agents_file)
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

    typer.echo(f"Applied batch {result.batch_id} in commit {result.commit_hash}")
