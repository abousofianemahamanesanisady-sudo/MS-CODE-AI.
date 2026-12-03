from __future__ import annotations

import re
from pathlib import Path

from fastapi import HTTPException

PROJECT_NAME = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9._-]{0,63}$")
MAX_FILE_BYTES = 512 * 1024
MAX_FILES_PER_PROJECT = 2000


def workspace_root(configured: str) -> Path:
    root = Path(configured).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    return root


def _inside(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def project_dir(root: Path, project: str, create: bool = False) -> Path:
    if not isinstance(project, str) or not PROJECT_NAME.fullmatch(project) or project in {".", ".."}:
        raise HTTPException(400, "Nom de projet invalide.")

    target = root / project
    if target.is_symlink():
        raise HTTPException(400, "Les liens symboliques de projet sont interdits.")
    if create:
        target.mkdir(parents=False, exist_ok=True)
    if target.is_symlink() or not target.exists() or not target.is_dir():
        raise HTTPException(404, "Projet introuvable.")

    resolved = target.resolve()
    if resolved.parent != root:
        raise HTTPException(400, "Chemin de projet interdit.")
    return resolved


def safe_file(project: Path, relative: str, create_parent: bool = False) -> Path:
    if not isinstance(relative, str) or not relative or "\x00" in relative:
        raise HTTPException(400, "Chemin de fichier invalide.")

    rel = Path(relative)
    if not rel.parts or rel.is_absolute() or any(part in {"", ".", ".."} for part in rel.parts):
        raise HTTPException(400, "Chemin de fichier invalide.")

    # Walk one directory at a time: never create folders through a symlink.
    parent = project
    for part in rel.parts[:-1]:
        parent = parent / part
        if parent.is_symlink():
            raise HTTPException(400, "Lien symbolique ou chemin interdit.")
        if parent.exists() and not parent.is_dir():
            raise HTTPException(400, "Un dossier attendu est un fichier.")
        if create_parent and not parent.exists():
            parent.mkdir()
        if parent.exists() and not _inside(parent.resolve(), project):
            raise HTTPException(400, "Chemin hors du projet interdit.")

    target = project.joinpath(rel)
    if target.is_symlink():
        raise HTTPException(400, "Lien symbolique ou chemin interdit.")
    if not _inside(target.parent.resolve(), project):
        raise HTTPException(400, "Chemin hors du projet interdit.")
    if target.exists() and not _inside(target.resolve(), project):
        raise HTTPException(400, "Chemin hors du projet interdit.")
    return target


def list_project_files(project: Path) -> list[dict]:
    items = []
    for item in project.rglob("*"):
        if item.is_symlink():
            continue
        if item.is_file():
            if len(items) >= MAX_FILES_PER_PROJECT:
                break
            try:
                size = item.stat().st_size
            except OSError:
                continue
            items.append({"path": item.relative_to(project).as_posix(), "size": size})
    return sorted(items, key=lambda x: x["path"])
