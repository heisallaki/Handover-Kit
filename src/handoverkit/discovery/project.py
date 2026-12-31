from pathlib import Path
from typing import Iterable

CONFIGURATION_FILES = {
    "pyproject.toml", "setup.py", "setup.cfg", "requirements.txt",
    "requirements-dev.txt", "Pipfile", "Pipfile.lock", "poetry.lock",
    "package.json", "package-lock.json", "yarn.lock", "pnpm-lock.yaml",
    "tsconfig.json", "jsconfig.json", "vite.config.js", "vite.config.ts",
    "webpack.config.js", "next.config.js", "next.config.ts",
    "Dockerfile", "docker-compose.yml", "compose.yaml", "compose.yml",
    ".gitignore", ".dockerignore", ".env.example", ".env.sample",
    "Makefile", "Cargo.toml", "go.mod", "composer.json", "Gemfile",
}

ENTRY_POINT_FILES = {
    "main.py", "app.py", "manage.py", "wsgi.py", "asgi.py",
    "main.js", "main.ts", "index.js", "index.ts", "server.js", "server.ts",
    "src/main.ts", "src/main.tsx", "src/index.tsx", "src/index.jsx",
    "src/main.jsx", "src/main.py",
}


def discover_configuration_files(files: Iterable[Path]) -> tuple[Path, ...]:
    return tuple(sorted(path for path in files if path.name in CONFIGURATION_FILES))


def discover_entry_points(files: Iterable[Path]) -> tuple[Path, ...]:
    return tuple(sorted(
        path for path in files
        if path.name in ENTRY_POINT_FILES or path.as_posix() in ENTRY_POINT_FILES
    ))
