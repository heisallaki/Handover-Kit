from pathlib import Path
from typing import Iterable

from handoverkit.models import ProjectReport, TechnologyFinding


def build_project_report(
    root: Path,
    files: Iterable[Path],
    directories: Iterable[Path],
    languages: tuple[TechnologyFinding, ...],
    frameworks: tuple[TechnologyFinding, ...],
    configuration_files: tuple[Path, ...],
    entry_points: tuple[Path, ...],
) -> ProjectReport:
    file_list = tuple(sorted(files))
    directory_list = tuple(sorted(directories))
    top_level = {
        path.parts[0]
        for path in (*file_list, *directory_list)
        if path.parts
    }

    return ProjectReport(
        root=root.resolve(),
        files=file_list,
        directories=directory_list,
        languages=languages,
        frameworks=frameworks,
        configuration_files=configuration_files,
        entry_points=entry_points,
        top_level_items=tuple(sorted(Path(item) for item in top_level)),
    )
