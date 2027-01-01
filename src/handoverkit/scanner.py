from pathlib import Path

from handoverkit.analysis.environment import discover_environment_variables
from handoverkit.discovery.frameworks import discover_frameworks, discover_languages
from handoverkit.discovery.project import (
    discover_configuration_files,
    discover_entry_points,
)
from handoverkit.discovery.structure import build_project_report
from handoverkit.models import ProjectReport
from handoverkit.utils.filesystem import inspect_filesystem


def scan_project(root: Path) -> ProjectReport:
    project_root = root.expanduser().resolve()
    files, directories = inspect_filesystem(project_root)
    languages = discover_languages(files)
    frameworks = discover_frameworks(project_root, files)
    configuration_files = discover_configuration_files(files)
    entry_points = discover_entry_points(files)
    environment_variables = discover_environment_variables(project_root, files)

    report = build_project_report(
        project_root,
        files,
        directories,
        languages,
        frameworks,
        configuration_files,
        entry_points,
    )
    return ProjectReport(
        root=report.root,
        files=report.files,
        directories=report.directories,
        languages=report.languages,
        frameworks=report.frameworks,
        configuration_files=report.configuration_files,
        entry_points=report.entry_points,
        top_level_items=report.top_level_items,
        environment_variables=environment_variables,
    )
