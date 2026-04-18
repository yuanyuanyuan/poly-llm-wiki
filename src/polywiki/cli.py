import typer

from polywiki.commands.abort import abort_command
from polywiki.commands.cleanup import cleanup_command
from polywiki.commands.confirm import confirm_command
from polywiki.commands.diff import diff_command
from polywiki.commands.ingest import ingest_command
from polywiki.commands.init import init_command
from polywiki.commands.manifest import manifest_command


app = typer.Typer(
    name="polywiki",
    help="PolyWiki CLI — compile raw notes into reviewable wiki previews.",
    no_args_is_help=True,
)


@app.callback()
def main() -> None:
    """PolyWiki CLI — compile raw notes into reviewable wiki previews."""


app.command(name="init")(init_command)
app.command(name="ingest")(ingest_command)
app.command(name="manifest")(manifest_command)
app.command(name="diff")(diff_command)
app.command(name="confirm")(confirm_command)
app.command(name="abort")(abort_command)
app.command(name="cleanup")(cleanup_command)
