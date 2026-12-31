from typer.testing import CliRunner

from handoverkit import __version__
from handoverkit.cli import app

runner = CliRunner()


def test_help_displays_application_information():
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "handoverkit" in result.output.lower()
    assert "scan" in result.output.lower()


def test_version_displays_installed_version():
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert f"Handover Kit {__version__}" in result.output


def test_package_version_is_defined():
    assert __version__ == "0.1.0"


def test_scan_command_reports_project(tmp_path):
    (tmp_path / "main.py").write_text("print('hello')")
    result = runner.invoke(app, ["scan", str(tmp_path)])
    assert result.exit_code == 0
    assert "Project:" in result.output
    assert "Python" in result.output
