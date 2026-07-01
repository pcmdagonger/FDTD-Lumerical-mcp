from __future__ import annotations

import asyncio
from typing import Any, Callable

import pytest

import fdtd_mcp.session_manager as session_module
from fdtd_mcp.tools import register_all_tools
from fake_lumapi import FakeFDTD, FakeLumapi


class ToolRegistry:
    def __init__(self) -> None:
        self.tools: dict[str, Callable[..., dict[str, Any]]] = {}

    def tool(self) -> Callable[[Callable[..., dict[str, Any]]], Callable[..., dict[str, Any]]]:
        def decorator(func: Callable[..., dict[str, Any]]) -> Callable[..., dict[str, Any]]:
            self.tools[func.__name__] = func
            return func

        return decorator


@pytest.fixture(autouse=True)
def reset_session(monkeypatch: pytest.MonkeyPatch, tmp_path) -> None:
    FakeFDTD.instances.clear()
    monkeypatch.setenv("FDTD_WORKSPACE", str(tmp_path))
    monkeypatch.setattr(session_module, "load_lumapi", lambda: FakeLumapi)
    monkeypatch.setattr(session_module, "find_lumapi_path", lambda: tmp_path / "lumapi.py")
    session_module.SESSION.close()


def test_registered_tools_smoke() -> None:
    registry = ToolRegistry()
    register_all_tools(registry)

    async def run_smoke() -> None:
        assert (await registry.tools["fdtd_status"]())["ok"] is True
        assert (await registry.tools["fdtd_start"]())["ok"] is True
        assert (await registry.tools["project_new"]())["ok"] is True
        script = await registry.tools["script_eval"]("answer = [1,2,3];", ["answer"])
        assert script["script"]["return_vars"]["answer"] == [1, 2, 3]
        saved = await registry.tools["project_save"]("smoke.fsp")
        assert saved["project"]["path"].endswith("smoke.fsp")

    asyncio.run(run_smoke())
