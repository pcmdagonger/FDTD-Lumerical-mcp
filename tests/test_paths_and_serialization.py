from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from fdtd_mcp.errors import FDTDMCPError
from fdtd_mcp.paths import list_workspace_files, resolve_workspace_path, workspace_root
from fdtd_mcp.serialization import to_jsonable


def test_workspace_path_allows_relative_path(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("FDTD_WORKSPACE", str(tmp_path))

    path = resolve_workspace_path("models/test.fsp")

    assert path == (tmp_path / "models" / "test.fsp").resolve()
    assert workspace_root() == tmp_path.resolve()


def test_workspace_path_blocks_outside(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("FDTD_WORKSPACE", str(tmp_path / "workspace"))

    with pytest.raises(FDTDMCPError) as exc:
        resolve_workspace_path(tmp_path / "outside.fsp")

    assert exc.value.error_type == "PathOutsideWorkspace"


def test_list_workspace_files(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("FDTD_WORKSPACE", str(tmp_path))
    (tmp_path / "a").mkdir()
    (tmp_path / "a" / "one.txt").write_text("1", encoding="utf-8")

    assert list_workspace_files() == ["a\\one.txt"] or list_workspace_files() == ["a/one.txt"]


def test_to_jsonable_handles_numpy_and_complex() -> None:
    value = {"arr": np.array([1, 2]), "scalar": np.float64(1.5), "z": 1 + 2j}

    assert to_jsonable(value) == {
        "arr": [1, 2],
        "scalar": 1.5,
        "z": {"real": 1.0, "imag": 2.0},
    }
