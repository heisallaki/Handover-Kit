import json
from pathlib import Path

from handoverkit.discovery.frameworks import discover_frameworks, discover_languages
from handoverkit.discovery.project import (
    discover_configuration_files,
    discover_entry_points,
)
from handoverkit.scanner import scan_project


def test_detects_languages_from_extensions():
    findings = discover_languages([
        Path("app/main.py"),
        Path("web/app.tsx"),
        Path("web/index.js"),
        Path("README.md"),
    ])
    assert {item.name for item in findings} == {"Python", "TypeScript", "JavaScript"}


def test_detects_manifest_dependencies_and_source_imports(tmp_path: Path):
    (tmp_path / "pyproject.toml").write_text(
        '[project]\ndependencies = ["fastapi>=0.100", "sqlalchemy"]\n'
    )
    (tmp_path / "main.py").write_text(
        "from fastapi import FastAPI\nimport sqlalchemy\n"
    )
    findings = discover_frameworks(
        tmp_path, [Path("pyproject.toml"), Path("main.py")]
    )
    by_name = {item.name: item for item in findings}
    assert by_name["FastAPI"].confidence == "confirmed"
    assert by_name["SQLAlchemy"].confidence == "confirmed"


def test_manifest_only_dependency_is_likely(tmp_path: Path):
    (tmp_path / "package.json").write_text(json.dumps({
        "dependencies": {"react": "^19.0.0", "vite": "^6.0.0"}
    }))
    findings = discover_frameworks(tmp_path, [Path("package.json")])
    assert {item.name for item in findings} == {"React", "Vite"}
    assert all(item.confidence == "likely" for item in findings)


def test_malformed_manifests_are_skipped(tmp_path: Path):
    (tmp_path / "package.json").write_text("{invalid")
    assert discover_frameworks(tmp_path, [Path("package.json")]) == ()


def test_discovers_configuration_and_entry_points():
    files = [
        Path("pyproject.toml"),
        Path("src/main.py"),
        Path("README.md"),
        Path(".env.example"),
    ]
    assert discover_configuration_files(files) == (
        Path(".env.example"), Path("pyproject.toml")
    )
    assert discover_entry_points(files) == (Path("src/main.py"),)


def test_scan_project_builds_report_without_reading_env_files(tmp_path: Path):
    (tmp_path / "main.py").write_text("print('hello')")
    (tmp_path / ".env").write_text("SECRET_TOKEN=do-not-read")
    (tmp_path / ".env.example").write_text("SECRET_TOKEN=")

    report = scan_project(tmp_path)

    assert Path("main.py") in report.files
    assert Path(".env") in report.files
    assert Path(".env.example") in report.configuration_files
    assert report.root == tmp_path.resolve()
    assert not any("do-not-read" in str(item) for item in report.frameworks)
