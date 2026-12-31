import os
from pathlib import Path

IGNORED_DIRECTORIES = {
    ".git", ".hg", ".svn", ".venv", "venv", "env",
    "node_modules", "__pycache__", ".pytest_cache",
    ".mypy_cache", ".ruff_cache", ".tox", ".nox",
    "build", "dist", "target", "coverage", ".next",
    ".nuxt", ".turbo", ".idea",
}

IGNORED_FILES = {".DS_Store", "Thumbs.db"}


def inspect_filesystem(root: Path) -> tuple[list[Path], list[Path]]:
    root = root.expanduser().resolve()

    if not root.exists():
        raise FileNotFoundError(f"Project directory does not exist: {root}")
    if not root.is_dir():
        raise NotADirectoryError(f"Project path is not a directory: {root}")

    files: list[Path] = []
    directories: list[Path] = []

    def handle_walk_error(error: OSError) -> None:
        if isinstance(error, PermissionError):
            return
        raise error

    for current_root, dirnames, filenames in os.walk(
        root,
        topdown=True,
        followlinks=False,
        onerror=handle_walk_error,
    ):
        current_path = Path(current_root)
        dirnames[:] = sorted(
            name for name in dirnames
            if name not in IGNORED_DIRECTORIES
            and not (current_path / name).is_symlink()
        )
        directories.extend(
            (current_path / name).relative_to(root) for name in dirnames
        )

        for name in sorted(filenames):
            path = current_path / name
            if name in IGNORED_FILES or path.is_symlink() or not path.is_file():
                continue
            files.append(path.relative_to(root))

    return sorted(files), sorted(directories)
