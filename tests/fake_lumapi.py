from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np


class FakeFDTD:
    instances: list["FakeFDTD"] = []

    def __init__(self, **kwargs: Any) -> None:
        self.kwargs = kwargs
        self.calls: list[tuple[str, tuple[Any, ...], dict[str, Any]]] = []
        self.closed = False
        self.vars = {"answer": np.array([1, 2, 3])}
        self.objects: dict[str, dict[str, Any]] = {}
        FakeFDTD.instances.append(self)

    def _record(self, name: str, *args: Any, **kwargs: Any) -> str:
        self.calls.append((name, args, kwargs))
        return name

    def close(self) -> None:
        self.closed = True
        self._record("close")

    def newproject(self) -> str:
        return self._record("newproject")

    def load(self, path: str) -> str:
        self.loaded_path = Path(path)
        return self._record("load", path)

    def save(self, path: str) -> str:
        self.saved_path = Path(path)
        self.saved_path.parent.mkdir(parents=True, exist_ok=True)
        self.saved_path.write_text("fake fsp", encoding="utf-8")
        return self._record("save", path)

    def eval(self, code: str) -> str:
        self.last_code = code
        return self._record("eval", code)

    def getv(self, name: str) -> Any:
        self._record("getv", name)
        return self.vars[name]

    def putv(self, name: str, value: Any) -> None:
        self.vars[name] = value
        self._record("putv", name, value)

    def addrect(self, properties: dict[str, Any] | None = None) -> dict[str, Any]:
        properties = dict(properties or {})
        name = properties.get("name", "rect")
        self.objects[name] = properties
        self._record("addrect", properties=properties)
        return {"name": name, "properties": properties}

    def setnamed(self, name: str, prop: str, value: Any) -> None:
        self.objects.setdefault(name, {})[prop] = value
        self._record("setnamed", name, prop, value)

    def getnamed(self, name: str, prop: str | None = None) -> Any:
        self._record("getnamed", name, prop)
        if prop is None:
            return self.objects[name]
        return self.objects[name][prop]

    def select(self, name: str) -> None:
        self.selected = name
        self._record("select", name)

    def delete(self) -> str:
        self.objects.pop(self.selected, None)
        return self._record("delete")

    def run(self) -> str:
        return self._record("run")

    def getresult(self, object_name: str, result_name: str) -> dict[str, Any]:
        self._record("getresult", object_name, result_name)
        return {"lambda": np.array([1.55e-6]), "T": np.array([0.9 + 0.1j])}

    def export(self, path: str) -> str:
        Path(path).write_text("fake export", encoding="utf-8")
        return self._record("export", path)


class FakeLumapi:
    FDTD = FakeFDTD
