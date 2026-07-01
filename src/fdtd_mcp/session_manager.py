"""Single-process FDTD session management."""

from __future__ import annotations

import threading
import time
from collections import OrderedDict
from pathlib import Path
from typing import Any

from .errors import FDTDMCPError
from .lumapi_loader import find_lumapi_path, load_lumapi
from .paths import resolve_workspace_path, workspace_root
from .serialization import to_jsonable


class SessionManager:
    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._fdtd: Any | None = None
        self._project_path: Path | None = None
        self._started_at: float | None = None
        self._hide = False

    def status(self) -> dict[str, Any]:
        with self._lock:
            lumapi_path: str | None
            try:
                lumapi_path = str(find_lumapi_path())
            except Exception:
                lumapi_path = None

            return {
                "active": self._fdtd is not None,
                "project_path": str(self._project_path) if self._project_path else None,
                "started_at": self._started_at,
                "uptime_sec": round(time.time() - self._started_at, 3) if self._started_at else None,
                "hide": self._hide,
                "workspace": str(workspace_root()),
                "lumapi_path": lumapi_path,
            }

    def start(self, project_path: str | None = None, hide: bool = False) -> dict[str, Any]:
        with self._lock:
            if self._fdtd is not None:
                return {"already_running": True, **self.status()}

            lumapi = load_lumapi()
            kwargs: dict[str, Any] = {"hide": hide}
            if project_path:
                resolved = resolve_workspace_path(project_path, must_exist=True)
                kwargs["project"] = str(resolved)
                self._project_path = resolved

            self._fdtd = lumapi.FDTD(**kwargs)
            self._started_at = time.time()
            self._hide = hide
            return {"already_running": False, **self.status()}

    def close(self) -> dict[str, Any]:
        with self._lock:
            if self._fdtd is None:
                return {"was_active": False, **self.status()}

            try:
                close = getattr(self._fdtd, "close", None)
                if callable(close):
                    close()
            finally:
                self._fdtd = None
                self._project_path = None
                self._started_at = None
            return {"was_active": True, **self.status()}

    def require_session(self) -> Any:
        if self._fdtd is None:
            raise FDTDMCPError(
                "NoActiveSession",
                "No active FDTD session.",
                "Call fdtd_start first.",
            )
        return self._fdtd

    def new_project(self) -> dict[str, Any]:
        with self._lock:
            fdtd = self.require_session()
            command = getattr(fdtd, "newproject", None)
            if callable(command):
                result = command()
            else:
                result = fdtd.eval("newproject;")
            self._project_path = None
            return {"result": to_jsonable(result), **self.status()}

    def load_project(self, path: str) -> dict[str, Any]:
        resolved = resolve_workspace_path(path, must_exist=True)
        with self._lock:
            fdtd = self.require_session()
            result = fdtd.load(str(resolved))
            self._project_path = resolved
            return {"result": to_jsonable(result), **self.status()}

    def save_project(self, path: str | None = None) -> dict[str, Any]:
        with self._lock:
            fdtd = self.require_session()
            if path:
                resolved = resolve_workspace_path(path)
            elif self._project_path:
                resolved = self._project_path
            else:
                resolved = resolve_workspace_path("untitled.fsp")

            resolved.parent.mkdir(parents=True, exist_ok=True)
            result = fdtd.save(str(resolved))
            self._project_path = resolved
            return {"path": str(resolved), "result": to_jsonable(result), **self.status()}

    def eval_script(self, code: str, return_vars: list[str] | None = None) -> dict[str, Any]:
        with self._lock:
            fdtd = self.require_session()
            result = fdtd.eval(code)
            returned = {}
            for var_name in return_vars or []:
                returned[var_name] = to_jsonable(fdtd.getv(var_name))
            return {"result": to_jsonable(result), "return_vars": returned}

    def run_script_file(self, path: str, return_vars: list[str] | None = None) -> dict[str, Any]:
        resolved = resolve_workspace_path(path, must_exist=True)
        code = resolved.read_text(encoding="utf-8")
        result = self.eval_script(code, return_vars)
        result["script_path"] = str(resolved)
        return result

    def add_object(self, command: str, properties: dict[str, Any] | None = None) -> dict[str, Any]:
        if not command.isidentifier() or not command.startswith("add"):
            raise FDTDMCPError(
                "InvalidObjectCommand",
                f"Object add command is not allowed: {command}",
                "Use a Lumerical constructor command such as addfdtd, addrect, addpower, or addgaussian.",
            )

        props = OrderedDict(properties or {})
        with self._lock:
            fdtd = self.require_session()
            method = getattr(fdtd, command, None)
            if not callable(method):
                raise FDTDMCPError(
                    "UnknownObjectCommand",
                    f"FDTD session has no command named {command}.",
                    "Check the Lumerical script command name.",
                )

            try:
                result = method(properties=props) if props else method()
            except TypeError:
                result = method()
                for key, value in props.items():
                    fdtd.set(key, value)
            return {"result": to_jsonable(result), "command": command, "properties": to_jsonable(props)}

    def set_object(self, name: str, properties: dict[str, Any]) -> dict[str, Any]:
        with self._lock:
            fdtd = self.require_session()
            for key, value in properties.items():
                fdtd.setnamed(name, key, value)
            return {"name": name, "properties": to_jsonable(properties)}

    def get_object(self, name: str, properties: list[str] | None = None) -> dict[str, Any]:
        with self._lock:
            fdtd = self.require_session()
            if properties:
                values = {prop: to_jsonable(fdtd.getnamed(name, prop)) for prop in properties}
                return {"name": name, "properties": values}

            try:
                value = fdtd.getnamed(name)
            except Exception as exc:
                raise FDTDMCPError(
                    "ObjectPropertiesRequired",
                    f"Could not read object {name} without explicit properties: {exc}",
                    "Pass properties such as ['x', 'y', 'z', 'x span'].",
                ) from exc
            return {"name": name, "value": to_jsonable(value)}

    def delete_object(self, name: str) -> dict[str, Any]:
        with self._lock:
            fdtd = self.require_session()
            fdtd.select(name)
            result = fdtd.delete()
            return {"name": name, "result": to_jsonable(result)}

    def run(self) -> dict[str, Any]:
        with self._lock:
            fdtd = self.require_session()
            result = fdtd.run()
            return {"result": to_jsonable(result)}

    def get_result(self, object_name: str, result_name: str) -> dict[str, Any]:
        with self._lock:
            fdtd = self.require_session()
            result = fdtd.getresult(object_name, result_name)
            return {"object_name": object_name, "result_name": result_name, "result": to_jsonable(result)}

    def export_data(self, path: str, script: str | None = None) -> dict[str, Any]:
        resolved = resolve_workspace_path(path)
        resolved.parent.mkdir(parents=True, exist_ok=True)
        with self._lock:
            fdtd = self.require_session()
            fdtd.putv("mcp_export_path", str(resolved))
            if script:
                result = fdtd.eval(script)
            else:
                export = getattr(fdtd, "export", None)
                if not callable(export):
                    raise FDTDMCPError(
                        "ExportScriptRequired",
                        "No generic fdtd.export(path) method is available in this lumapi session.",
                        "Pass a Lumerical export script that uses the variable mcp_export_path.",
                    )
                result = export(str(resolved))
            return {"path": str(resolved), "result": to_jsonable(result)}


SESSION = SessionManager()
