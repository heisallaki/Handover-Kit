from pathlib import Path

from handoverkit.analysis.environment import discover_environment_variables
from handoverkit.scanner import scan_project


def test_matches_declared_and_referenced_variables(tmp_path: Path):
    (tmp_path / ".env.example").write_text(
        "DATABASE_URL=\nAPI_KEY=placeholder\nUNUSED_FLAG=true\n"
    )
    (tmp_path / "app.py").write_text(
        'import os\n'
        'database = os.getenv("DATABASE_URL")\n'
        'key = os.environ.get("API_KEY")\n'
        'token = os.environ["ACCESS_TOKEN"]\n'
    )

    findings = discover_environment_variables(
        tmp_path, [Path(".env.example"), Path("app.py")]
    )
    by_name = {item.name: item for item in findings}

    assert by_name["DATABASE_URL"].status == "configured"
    assert by_name["API_KEY"].status == "configured"
    assert by_name["ACCESS_TOKEN"].status == "missing-declaration"
    assert by_name["UNUSED_FLAG"].status == "unused-declaration"


def test_detects_javascript_environment_references(tmp_path: Path):
    (tmp_path / "web.ts").write_text(
        "const api = import.meta.env.VITE_API_URL;\n"
        "const mode = process.env['APP_MODE'];\n"
    )
    findings = discover_environment_variables(tmp_path, [Path("web.ts")])
    by_name = {item.name: item for item in findings}

    assert by_name["VITE_API_URL"].status == "missing-declaration"
    assert by_name["APP_MODE"].status == "missing-declaration"


def test_env_files_are_never_read(tmp_path: Path):
    (tmp_path / ".env").write_text("SECRET_TOKEN=private-value\n")
    (tmp_path / ".env.production").write_text("PROD_KEY=private-value\n")
    (tmp_path / "app.py").write_text('import os\nos.getenv("SECRET_TOKEN")\n')

    findings = discover_environment_variables(
        tmp_path,
        [Path(".env"), Path(".env.production"), Path("app.py")],
    )

    assert len(findings) == 1
    assert findings[0].name == "SECRET_TOKEN"
    assert findings[0].status == "missing-declaration"
    assert "private-value" not in repr(findings)


def test_declaration_values_are_not_returned(tmp_path: Path):
    (tmp_path / ".env.example").write_text("API_TOKEN=example-secret-value\n")
    findings = discover_environment_variables(tmp_path, [Path(".env.example")])

    assert findings[0].name == "API_TOKEN"
    assert "example-secret-value" not in repr(findings)


def test_scan_project_includes_environment_findings(tmp_path: Path):
    (tmp_path / "main.py").write_text('import os\nos.getenv("APP_SECRET")\n')
    (tmp_path / ".env.example").write_text("APP_SECRET=\n")

    report = scan_project(tmp_path)

    assert len(report.environment_variables) == 1
    assert report.environment_variables[0].status == "configured"
