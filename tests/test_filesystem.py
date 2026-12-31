from pathlib import Path

import pytest

from handoverkit.utils.filesystem import inspect_filesystem


def test_discovers_files_and_directories(tmp_path: Path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.py").write_text("print('hello')")
    (tmp_path / "README.md").write_text("# Project")
    files, directories = inspect_filesystem(tmp_path)
    assert Path("README.md") in files
    assert Path("src/main.py") in files
    assert Path("src") in directories


def test_ignores_excluded_directories(tmp_path: Path):
    for name in (".git", ".venv", "node_modules", "__pycache__"):
        folder = tmp_path / name
        folder.mkdir()
        (folder / "ignored.txt").write_text("data")
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.py").write_text("")
    files, directories = inspect_filesystem(tmp_path)
    assert files == [Path("src/main.py")]
    assert directories == [Path("src")]


def test_ignores_system_files(tmp_path: Path):
    (tmp_path / ".DS_Store").write_text("data")
    (tmp_path / "Thumbs.db").write_text("data")
    (tmp_path / "main.py").write_text("")
    files, _ = inspect_filesystem(tmp_path)
    assert files == [Path("main.py")]


def test_rejects_nonexistent_directory(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        inspect_filesystem(tmp_path / "missing")


def test_rejects_file_as_project_root(tmp_path: Path):
    file_path = tmp_path / "project.txt"
    file_path.write_text("data")
    with pytest.raises(NotADirectoryError):
        inspect_filesystem(file_path)


def test_does_not_follow_symbolic_links(tmp_path: Path):
    external = tmp_path.parent / "external-project"
    external.mkdir(exist_ok=True)
    (external / "secret.txt").write_text("external")
    (tmp_path / "linked-project").symlink_to(external)
    files, directories = inspect_filesystem(tmp_path)
    assert Path("linked-project") not in directories
    assert Path("linked-project/secret.txt") not in files
