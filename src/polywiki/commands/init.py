import json
from typing import Annotated

import typer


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
    result = {
        "status": "not_implemented",
        "project": project,
        "message": "polywiki init scaffold wiring is planned in Phase 1 Plan 02.",
    }

    if json_mode:
        typer.echo(json.dumps(result, ensure_ascii=False))
        return

    typer.echo(f"PolyWiki init for {project}: not implemented yet")
