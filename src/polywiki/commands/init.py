from pathlib import Path
from typing import Annotated

import typer

from polywiki.config.loader import load_global_defaults
from polywiki.config.models import ErrorEnvelope
from polywiki.scaffold import create_project_scaffold


def init_command(
    project: Annotated[str, typer.Argument(help="Project name to initialize.")],
    json_mode: Annotated[
        bool,
        typer.Option(
            "--json",
            help="Emit a machine-readable JSON response.",
        ),
    ] = False,
) -> None:
    try:
        project_root = Path.cwd() / project
        global_root = Path.home() / ".polywiki" / "global"
        settings = load_global_defaults(global_root)
        result = create_project_scaffold(project_root, project, settings)
    except Exception as exc:
        error = ErrorEnvelope(
            error_code="init_failed",
            message=str(exc),
        )
        if json_mode:
            typer.echo(error.model_dump_json())
        else:
            typer.echo(f"Error: {error.message}", err=True)
        raise typer.Exit(1) from exc

    if json_mode:
        typer.echo(result.model_dump_json())
        return

    typer.echo(f"Initialized PolyWiki project at {result.project_root}")
