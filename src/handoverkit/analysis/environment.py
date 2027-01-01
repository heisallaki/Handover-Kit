import re
from pathlib import Path
from typing import Iterable

from handoverkit.models import EnvironmentVariable

DECLARATION_FILES = {".env.example", ".env.sample"}
SOURCE_SUFFIXES = {
    ".py", ".pyi", ".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx",
    ".mts", ".cts", ".java", ".kt", ".kts", ".go", ".rs", ".rb",
    ".php", ".cs", ".cpp", ".cc", ".c", ".h", ".hpp", ".swift",
    ".dart", ".lua", ".r", ".scala", ".sh", ".bash", ".zsh",
}
MAX_SOURCE_BYTES = 1_000_000
NAME = r"([A-Za-z_][A-Za-z0-9_]*)"

REFERENCE_PATTERNS = (
    re.compile(r"\b(?:os\.)?getenv\s*\(\s*['\"]" + NAME + r"['\"]"),
    re.compile(r"\b(?:os\.)?environ(?:ment)?\.get\s*\(\s*['\"]" + NAME + r"['\"]"),
    re.compile(r"\b(?:os\.)?environ(?:ment)?\s*\[\s*['\"]" + NAME + r"['\"]\s*\]"),
    re.compile(r"\bprocess\.env\." + NAME + r"\b"),
    re.compile(r"\bprocess\.env\s*\[\s*['\"]" + NAME + r"['\"]\s*\]"),
    re.compile(r"\bimport\.meta\.env\." + NAME + r"\b"),
    re.compile(r"\bimport\.meta\.env\s*\[\s*['\"]" + NAME + r"['\"]\s*\]"),
    re.compile(r"\bDeno\.env\.get\s*\(\s*['\"]" + NAME + r"['\"]"),
    re.compile(r"\bENV\s*\[\s*['\"]" + NAME + r"['\"]\s*\]"),
    re.compile(r"\bSystem\.getenv\s*\(\s*['\"]" + NAME + r"['\"]"),
    re.compile(r"\bEnvironment\.GetEnvironmentVariable\s*\(\s*['\"]" + NAME + r"['\"]"),
    re.compile(r"\bos\.Getenv\s*\(\s*['\"]" + NAME + r"['\"]"),
)


def _read_source(root: Path, relative: Path) -> str | None:
    try:
        path = root / relative
        if path.stat().st_size > MAX_SOURCE_BYTES:
            return None
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return None


def _declared_names(root: Path, files: set[Path]) -> dict[str, set[str]]:
    declared: dict[str, set[str]] = {}
    for relative in sorted(files):
        if relative.name not in DECLARATION_FILES:
            continue
        source = _read_source(root, relative)
        if source is None:
            continue
        for line in source.splitlines():
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            key = stripped.split("=", 1)[0].strip()
            if key.startswith("export "):
                key = key[7:].strip()
            if re.fullmatch(NAME, key):
                declared.setdefault(key, set()).add(relative.as_posix())
    return declared


def _referenced_names(root: Path, files: set[Path]) -> dict[str, set[str]]:
    referenced: dict[str, set[str]] = {}
    for relative in sorted(files):
        if relative.suffix.lower() not in SOURCE_SUFFIXES:
            continue
        source = _read_source(root, relative)
        if source is None:
            continue
        for pattern in REFERENCE_PATTERNS:
            for name in pattern.findall(source):
                referenced.setdefault(name, set()).add(relative.as_posix())
    return referenced


def discover_environment_variables(
    root: Path, files: Iterable[Path]
) -> tuple[EnvironmentVariable, ...]:
    """Compare literal environment-variable references with example declarations."""
    file_set = set(files)
    declared = _declared_names(root, file_set)
    referenced = _referenced_names(root, file_set)
    findings: list[EnvironmentVariable] = []

    for name in sorted(set(declared) | set(referenced)):
        declarations = tuple(sorted(declared.get(name, set())))
        references = tuple(sorted(referenced.get(name, set())))
        if declarations and references:
            status = "configured"
            confidence = "confirmed"
        elif references:
            status = "missing-declaration"
            confidence = "confirmed"
        else:
            status = "unused-declaration"
            confidence = "unverified"

        findings.append(EnvironmentVariable(
            name=name,
            declarations=declarations,
            references=references,
            status=status,
            confidence=confidence,
        ))

    return tuple(findings)
