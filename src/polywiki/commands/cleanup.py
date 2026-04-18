from typing import Annotated

import typer

from polywiki.cleanup import DEFAULT_RETENTION_DAYS, cleanup_previews
from polywiki.commands.common import emit_error, emit_json, resolve_project_root


def cleanup_command(
    days: Annotated[
        int,
        typer.Option(
            "--days",
            min=0,
            help="Delete preview batches older than this many days.",
        ),
    ] = DEFAULT_RETENTION_DAYS,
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
        result = cleanup_previews(project_root, retention_days=days)
    except Exception as exc:
        emit_error(exc, json_mode, default_code="cleanup_failed")
        raise typer.Exit(1) from exc

    if json_mode:
        emit_json(result)
        return

    typer.echo(
        f"Deleted {result.deleted_count} preview batch(es) older than {result.retention_days} days."
    )
    if result.deleted_batches:
        typer.echo(f"Deleted: {', '.join(result.deleted_batches)}")
    if result.retained_batches:
        typer.echo(f"Retained: {', '.join(result.retained_batches)}")
