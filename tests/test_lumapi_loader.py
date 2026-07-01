from __future__ import annotations

import sys
from pathlib import Path

import pytest

from fdtd_mcp.errors import FDTDMCPError
from fdtd_mcp import lumapi_loader


def test_find_lumapi_path_from_env_file(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    lumapi_file = tmp_path / "lumapi.py"
    lumapi_file.write_text("# fake", encoding="utf-8")

    monkeypatch.setenv("LUMERICAL_API_PATH", str(lumapi_file))

    assert lumapi_loader.find_lumapi_path() == lumapi_file.resolve()


def test_find_lumapi_path_from_env_directory(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    api_dir = tmp_path / "api" / "python"
    api_dir.mkdir(parents=True)
    lumapi_file = api_dir / "lumapi.py"
    lumapi_file.write_text("# fake", encoding="utf-8")

    monkeypatch.setenv("LUMERICAL_API_PATH", str(api_dir))

    assert lumapi_loader.find_lumapi_path() == lumapi_file.resolve()


def test_find_lumapi_path_from_glob(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    lumapi_file = tmp_path / "v251" / "Lumerical" / "api" / "python" / "lumapi.py"
    lumapi_file.parent.mkdir(parents=True)
    lumapi_file.write_text("# fake", encoding="utf-8")

    monkeypatch.delenv("LUMERICAL_API_PATH", raising=False)
    monkeypatch.setattr(lumapi_loader.glob, "glob", lambda _pattern: [str(lumapi_file)])

    assert lumapi_loader.find_lumapi_path() == lumapi_file.resolve()


def test_load_lumapi_imports_from_discovered_file(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    lumapi_file = tmp_path / "lumapi.py"
    lumapi_file.write_text("class FDTD:\n    pass\n", encoding="utf-8")

    monkeypatch.setenv("LUMERICAL_API_PATH", str(lumapi_file))
    sys.modules.pop("lumapi", None)

    module = lumapi_loader.load_lumapi()

    assert hasattr(module, "FDTD")
    sys.modules.pop("lumapi", None)


def test_missing_lumapi_reports_clear_error(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LUMERICAL_API_PATH", r"C:\missing\lumapi.py")

    with pytest.raises(FDTDMCPError) as exc:
        lumapi_loader.find_lumapi_path()

    assert exc.value.error_type == "LumapiNotFound"
