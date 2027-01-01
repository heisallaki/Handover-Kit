from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from handoverkit import __version__
from handoverkit.scanner import scan_project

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


@app.command()
def scan(
    path: Path = typer.Argument(
        Path("."),
        exists=True,
        file_okay=False,
        dir_okay=True,
        readable=True,
        resolve_path=True,
        help="Project directory to inspect.",
    ),
) -> None:
    try:
        report = scan_project(path)
    except (OSError, ValueError) as error:
        console.print(f"[red]Scan failed:[/red] {error}")
        raise typer.Exit(code=1) from error

    console.print(f"\n[bold]Project:[/bold] {report.root}")
    console.print(
        f"[bold]Inventory:[/bold] {len(report.files)} files, "
        f"{len(report.directories)} directories"
    )

    if report.languages:
        table = Table(title="Languages")
        table.add_column("Language")
        table.add_column("Evidence files", justify="right")
        for finding in report.languages:
            table.add_row(finding.name, str(len(finding.evidence)))
        console.print(table)

    if report.frameworks:
        table = Table(title="Frameworks and libraries")
        table.add_column("Technology")
        table.add_column("Category")
        table.add_column("Confidence")
        table.add_column("Evidence")
        for finding in report.frameworks:
            table.add_row(
                finding.name,
                finding.category,
                finding.confidence,
                ", ".join(finding.evidence),
            )
        console.print(table)

    if report.environment_variables:
        table = Table(title="Environment variables")
        table.add_column("Variable")
        table.add_column("Status")
        table.add_column("Declarations")
        table.add_column("Source references")
        for finding in report.environment_variables:
            table.add_row(
                finding.name,
                finding.status,
                ", ".join(finding.declarations) or "-",
                ", ".join(finding.references) or "-",
            )
        console.print(table)
    else:
        console.print("\n[bold]Environment variables:[/bold] none detected")

    if report.configuration_files:
        console.print("\n[bold]Configuration files[/bold]")
        for item in report.configuration_files:
            console.print(f"  {item.as_posix()}")

    if report.entry_points:
        console.print("\n[bold]Possible entry points[/bold]")
        for item in report.entry_points:
            console.print(f"  {item.as_posix()}")

    if report.top_level_items:
        console.print("\n[bold]Top-level structure[/bold]")
        for item in report.top_level_items:
            console.print(f"  {item.as_posix()}/")
