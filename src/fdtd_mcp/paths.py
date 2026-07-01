"""Workspace path guards for file operations."""

from __future__ import annotations

import os
from pathlib import Path

from .errors import FDTDMCPError


def workspace_root() -> Path:
    configured = os.environ.get("FDTD_WORKSPACE")
    root = Path(configured) if configured else Path.cwd() / "workspace"
    return root.resolve()


def ensure_workspace() -> Path:
    root = workspace_root()
    root.mkdir(parents=True, exist_ok=True)
    return root


def resolve_workspace_path(path: str | os.PathLike[str], *, must_exist: bool = False) -> Path:
    root = ensure_workspace()
    candidate = Path(path)
    if not candidate.is_absolute():
        candidate = root / candidate
    resolved = candidate.resolve(strict=must_exist)

    if not resolved.is_relative_to(root):
        raise FDTDMCPError(
            "PathOutsideWorkspace",
            f"Path is outside FDTD_WORKSPACE: {resolved}",
            f"Use a path under {root}.",
        )

    return resolved


def list_workspace_files() -> list[str]:
    root = ensure_workspace()
    files: list[str] = []
    for path in sorted(root.rglob("*")):
        if path.is_file():
            files.append(str(path.relative_to(root)))
    return files
