from __future__ import annotations

from pathlib import Path

import pytest

import fdtd_mcp.session_manager as session_module
from fdtd_mcp.errors import FDTDMCPError
from fdtd_mcp.session_manager import SessionManager
from fake_lumapi import FakeFDTD, FakeLumapi


@pytest.fixture(autouse=True)
def reset_fake() -> None:
    FakeFDTD.instances.clear()


@pytest.fixture
def manager(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> SessionManager:
    monkeypatch.setenv("FDTD_WORKSPACE", str(tmp_path))
    monkeypatch.setattr(session_module, "load_lumapi", lambda: FakeLumapi)
    monkeypatch.setattr(session_module, "find_lumapi_path", lambda: tmp_path / "lumapi.py")
    return SessionManager()


def test_session_start_close_status(manager: SessionManager) -> None:
    start = manager.start(hide=False)

    assert start["active"] is True
    assert start["already_running"] is False
    assert FakeFDTD.instances[0].kwargs == {"hide": False}

    close = manager.close()

    assert close["was_active"] is True
    assert close["active"] is False
    assert FakeFDTD.instances[0].closed is True


def test_project_load_and_save_stay_in_workspace(manager: SessionManager, tmp_path: Path) -> None:
    project = tmp_path / "model.fsp"
    project.write_text("fake", encoding="utf-8")
    manager.start()

    loaded = manager.load_project("model.fsp")
    saved = manager.save_project("saved/model.fsp")

    assert loaded["project_path"] == str(project.resolve())
    assert Path(saved["path"]).is_file()


def test_script_eval_returns_variables(manager: SessionManager) -> None:
    manager.start()

    result = manager.eval_script("answer = [1,2,3];", ["answer"])

    assert result["return_vars"]["answer"] == [1, 2, 3]


def test_object_lifecycle(manager: SessionManager) -> None:
    manager.start()

    added = manager.add_object("addrect", {"name": "core", "x span": 1e-6})
    manager.set_object("core", {"y span": 2e-6})
    got = manager.get_object("core", ["x span", "y span"])
    deleted = manager.delete_object("core")

    assert added["command"] == "addrect"
    assert got["properties"] == {"x span": 1e-6, "y span": 2e-6}
    assert deleted["name"] == "core"


def test_invalid_object_add_command_is_rejected(manager: SessionManager) -> None:
    manager.start()

    with pytest.raises(FDTDMCPError) as exc:
        manager.add_object("eval", {})

    assert exc.value.error_type == "InvalidObjectCommand"


def test_run_result_and_export(manager: SessionManager) -> None:
    manager.start()

    run = manager.run()
    result = manager.get_result("monitor", "T")
    export = manager.export_data("exports/result.txt")

    assert run["result"] == "run"
    assert result["result"]["T"] == [{"real": 0.9, "imag": 0.1}]
    assert Path(export["path"]).is_file()


def test_project_load_blocks_outside_workspace(manager: SessionManager, tmp_path: Path) -> None:
    outside = tmp_path.parent / "outside.fsp"
    outside.write_text("fake", encoding="utf-8")
    manager.start()

    with pytest.raises(FDTDMCPError) as exc:
        manager.load_project(str(outside))

    assert exc.value.error_type == "PathOutsideWorkspace"
