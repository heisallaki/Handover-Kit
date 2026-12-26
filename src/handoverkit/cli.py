import typer
from rich.console import Console

from handoverkit import __version__

app = typer.Typer(
    name="handoverkit",
    help="Analyse software projects and prepare handover documentation.",
    no_args_is_help=True,
)
console = Console()


def version_callback(value: bool) -> None:
    if value:
        console.print(f"Handover Kit {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: bool = typer.Option(
        False,
        "--version",
        callback=version_callback,
        is_eager=True,
        help="Show the installed version and exit.",
    ),
) -> None:
    pass


if __name__ == "__main__":
    app()
