import ast
import json
import re
import tomllib
from pathlib import Path
from typing import Iterable

from handoverkit.models import TechnologyFinding

LANGUAGE_EXTENSIONS = {
    ".py": "Python", ".pyi": "Python",
    ".js": "JavaScript", ".jsx": "JavaScript", ".mjs": "JavaScript", ".cjs": "JavaScript",
    ".ts": "TypeScript", ".tsx": "TypeScript", ".mts": "TypeScript", ".cts": "TypeScript",
    ".java": "Java", ".kt": "Kotlin", ".kts": "Kotlin",
    ".go": "Go", ".rs": "Rust", ".rb": "Ruby", ".php": "PHP",
    ".cs": "C#", ".cpp": "C++", ".cc": "C++", ".c": "C", ".h": "C/C++", ".hpp": "C++",
    ".swift": "Swift", ".dart": "Dart", ".lua": "Lua",
    ".r": "R", ".scala": "Scala", ".sh": "Shell", ".bash": "Shell",
    ".zsh": "Shell", ".sql": "SQL",
}

PACKAGE_MAP = {
    "fastapi": ("FastAPI", "framework"),
    "django": ("Django", "framework"),
    "flask": ("Flask", "framework"),
    "starlette": ("Starlette", "framework"),
    "sqlalchemy": ("SQLAlchemy", "library"),
    "pydantic": ("Pydantic", "library"),
    "typer": ("Typer", "library"),
    "pytest": ("pytest", "testing"),
    "react": ("React", "library"),
    "next": ("Next.js", "framework"),
    "vue": ("Vue", "library"),
    "nuxt": ("Nuxt", "framework"),
    "@angular/core": ("Angular", "framework"),
    "svelte": ("Svelte", "library"),
    "express": ("Express", "framework"),
    "fastify": ("Fastify", "framework"),
    "vite": ("Vite", "build-tool"),
    "prisma": ("Prisma", "library"),
    "@prisma/client": ("Prisma", "library"),
    "drizzle-orm": ("Drizzle ORM", "library"),
}

PYTHON_IMPORT_MAP = {
    "fastapi": "fastapi", "django": "django", "flask": "flask",
    "starlette": "starlette", "sqlalchemy": "sqlalchemy",
    "pydantic": "pydantic", "typer": "typer", "pytest": "pytest",
}
JS_IMPORT_MAP = set(PACKAGE_MAP)
MAX_SOURCE_BYTES = 1_000_000


def discover_languages(files: Iterable[Path]) -> tuple[TechnologyFinding, ...]:
    evidence: dict[str, list[str]] = {}
    for path in files:
        language = LANGUAGE_EXTENSIONS.get(path.suffix.lower())
        if language:
            evidence.setdefault(language, []).append(path.as_posix())

    return tuple(
        TechnologyFinding(name, "language", tuple(sorted(paths)), "confirmed")
        for name, paths in sorted(evidence.items())
    )


def _normalise_requirement(value: str) -> str:
    match = re.match(r"\s*([A-Za-z0-9_.-]+)", value)
    return match.group(1).lower().replace("_", "-") if match else ""


def _read_text(root: Path, relative: Path) -> str | None:
    try:
        path = root / relative
        if path.stat().st_size > MAX_SOURCE_BYTES:
            return None
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return None


def _manifest_dependencies(root: Path, files: set[Path]) -> dict[str, set[str]]:
    dependencies: dict[str, set[str]] = {}

    pyproject = Path("pyproject.toml")
    if pyproject in files:
        source = _read_text(root, pyproject)
        if source is not None:
            try:
                data = tomllib.loads(source)
                project = data.get("project", {})
                values = list(project.get("dependencies", []))
                for group in project.get("optional-dependencies", {}).values():
                    values.extend(group)
                for value in values:
                    name = _normalise_requirement(value)
                    if name:
                        dependencies.setdefault(name, set()).add(pyproject.as_posix())
            except (tomllib.TOMLDecodeError, TypeError, AttributeError):
                pass

    for manifest in (Path("requirements.txt"), Path("requirements-dev.txt")):
        if manifest not in files:
            continue
        source = _read_text(root, manifest)
        if source is None:
            continue
        for line in source.splitlines():
            value = line.strip()
            if not value or value.startswith(("#", "-", "git+")):
                continue
            name = _normalise_requirement(value)
            if name:
                dependencies.setdefault(name, set()).add(manifest.as_posix())

    package_json = Path("package.json")
    if package_json in files:
        source = _read_text(root, package_json)
        if source is not None:
            try:
                data = json.loads(source)
                for section in (
                    "dependencies", "devDependencies",
                    "peerDependencies", "optionalDependencies",
                ):
                    values = data.get(section, {})
                    if isinstance(values, dict):
                        for name in values:
                            if isinstance(name, str):
                                dependencies.setdefault(name.lower(), set()).add(
                                    package_json.as_posix()
                                )
            except (json.JSONDecodeError, AttributeError, TypeError):
                pass

    return dependencies


def _source_imports(root: Path, files: set[Path]) -> dict[str, set[str]]:
    found: dict[str, set[str]] = {}
    js_pattern = re.compile(
        r"""(?:\bfrom\s+|\bimport\s+|\brequire\s*\(\s*|import\s*\(\s*)['"]([^'"]+)['"]"""
    )

    for path in files:
        suffix = path.suffix.lower()
        source = _read_text(root, path)
        if source is None:
            continue

        if suffix in {".py", ".pyi"}:
            try:
                tree = ast.parse(source)
            except SyntaxError:
                continue

            modules: set[str] = set()
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    modules.update(alias.name.split(".")[0] for alias in node.names)
                elif isinstance(node, ast.ImportFrom) and node.module:
                    modules.add(node.module.split(".")[0])

            for module in modules:
                if module in PYTHON_IMPORT_MAP:
                    found.setdefault(module, set()).add(path.as_posix())

        elif suffix in {".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".mts", ".cts"}:
            for imported in js_pattern.findall(source):
                package = imported.split("/")[0]
                if imported.startswith("@") and "/" in imported:
                    package = "/".join(imported.split("/")[:2])
                if package in JS_IMPORT_MAP:
                    found.setdefault(package, set()).add(path.as_posix())

    return found


def discover_frameworks(root: Path, files: Iterable[Path]) -> tuple[TechnologyFinding, ...]:
    file_set = set(files)
    dependencies = _manifest_dependencies(root, file_set)
    imports = _source_imports(root, file_set)
    findings: dict[tuple[str, str], TechnologyFinding] = {}

    for package in sorted(set(dependencies) | set(imports)):
        mapped = PACKAGE_MAP.get(package)
        if mapped is None:
            continue

        name, category = mapped
        evidence = tuple(sorted(dependencies.get(package, set()) | imports.get(package, set())))
        confidence = "confirmed" if imports.get(package) else "likely"
        key = (name, category)
        previous = findings.get(key)

        if previous:
            evidence = tuple(sorted(set(previous.evidence) | set(evidence)))
            if previous.confidence == "confirmed":
                confidence = "confirmed"

        findings[key] = TechnologyFinding(name, category, evidence, confidence)

    return tuple(sorted(findings.values(), key=lambda item: (item.category, item.name)))
