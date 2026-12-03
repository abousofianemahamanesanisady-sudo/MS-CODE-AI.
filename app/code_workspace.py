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

def project_dir(root: Path, project: str, create: bool = False) -> Path:
    if not PROJECT_NAME.fullmatch(project) or project in {".", ".."}:
        raise HTTPException(400, "Nom de projet invalide.")
    target = root / project
    if create:
        target.mkdir(parents=True, exist_ok=True)
    resolved = target.resolve()
    if resolved.parent != root:
        raise HTTPException(400, "Chemin de projet interdit.")
    if not resolved.exists() or not resolved.is_dir():
        raise HTTPException(404, "Projet introuvable.")
    return resolved

def safe_file(project: Path, relative: str, create_parent: bool = False) -> Path:
    rel = Path(relative)
    if not relative or rel.is_absolute() or any(part in {"", ".", ".."} for part in rel.parts):
        raise HTTPException(400, "Chemin de fichier invalide.")
    target = project.joinpath(rel)
    if create_parent:
        target.parent.mkdir(parents=True, exist_ok=True)
    parent = target.parent.resolve()
    if parent != project and project not in parent.parents:
        raise HTTPException(400, "Chemin hors du projet interdit.")
    if target.exists() and (target.is_symlink() or not target.resolve().is_relative_to(project)):
        raise HTTPException(400, "Lien symbolique ou chemin interdit.")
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
