from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class TechnologyFinding:
    name: str
    category: str
    evidence: tuple[str, ...]
    confidence: str


@dataclass(frozen=True)
class EnvironmentVariable:
    name: str
    declarations: tuple[str, ...]
    references: tuple[str, ...]
    status: str
    confidence: str


@dataclass(frozen=True)
class ProjectReport:
    root: Path
    files: tuple[Path, ...]
    directories: tuple[Path, ...]
    languages: tuple[TechnologyFinding, ...]
    frameworks: tuple[TechnologyFinding, ...]
    configuration_files: tuple[Path, ...]
    entry_points: tuple[Path, ...]
    top_level_items: tuple[Path, ...]
    environment_variables: tuple[EnvironmentVariable, ...] = ()
