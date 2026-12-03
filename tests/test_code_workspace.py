from pathlib import Path

import pytest
from fastapi import HTTPException

from app.code_workspace import workspace_root, project_dir, safe_file, list_project_files


def test_project_create_and_file_roundtrip(tmp_path: Path):
    root = workspace_root(str(tmp_path / "workspace"))
    project = project_dir(root, "demo", create=True)
    target = safe_file(project, "src/main.py", create_parent=True)
    target.write_text("print('ok')", encoding="utf-8")
    assert safe_file(project, "src/main.py").read_text(encoding="utf-8") == "print('ok')"
    assert list_project_files(project) == [{"path": "src/main.py", "size": 11}]


def test_reject_project_traversal(tmp_path: Path):
    root = workspace_root(str(tmp_path))
    with pytest.raises(HTTPException):
        project_dir(root, "../outside", create=True)


def test_reject_project_symlink(tmp_path: Path):
    root = workspace_root(str(tmp_path / "workspace"))
    outside = tmp_path / "outside"
    outside.mkdir()
    (root / "linked").symlink_to(outside, target_is_directory=True)
    with pytest.raises(HTTPException):
        project_dir(root, "linked")


def test_reject_file_traversal(tmp_path: Path):
    root = workspace_root(str(tmp_path))
    project = project_dir(root, "demo", create=True)
    with pytest.raises(HTTPException):
        safe_file(project, "../secret.txt")


def test_reject_symlink_file(tmp_path: Path):
    root = workspace_root(str(tmp_path / "workspace"))
    project = project_dir(root, "demo", create=True)
    outside = tmp_path / "outside.txt"
    outside.write_text("secret", encoding="utf-8")
    (project / "secret.txt").symlink_to(outside)
    with pytest.raises(HTTPException):
        safe_file(project, "secret.txt")


def test_reject_symlink_parent_before_creating_child(tmp_path: Path):
    root = workspace_root(str(tmp_path / "workspace"))
    project = project_dir(root, "demo", create=True)
    outside = tmp_path / "outside"
    outside.mkdir()
    (project / "linked").symlink_to(outside, target_is_directory=True)
    with pytest.raises(HTTPException):
        safe_file(project, "linked/new.txt", create_parent=True)
    assert list(outside.iterdir()) == []


def test_reject_invalid_project_names(tmp_path: Path):
    root = workspace_root(str(tmp_path))
    for name in ["", ".", "..", "has space", "a" * 65]:
        with pytest.raises(HTTPException):
            project_dir(root, name, create=True)
