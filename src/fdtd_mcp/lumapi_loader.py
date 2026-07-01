"""Locate and import Ansys Lumerical's bundled lumapi module."""

from __future__ import annotations

import glob
import importlib.util
import os
import sys
from pathlib import Path
from types import ModuleType

from .errors import FDTDMCPError


WINDOWS_LUMAPI_PATTERNS = (
    r"C:\Program Files\Lumerical\*\api\python\lumapi.py",
    r"C:\Program Files\Ansys Inc\*\Lumerical\api\python\lumapi.py",
)


def _normalize_env_path(raw_path: str) -> Path:
    path = Path(raw_path)
    if path.is_dir():
        path = path / "lumapi.py"
    return path


def find_lumapi_path() -> Path:
    env_path = os.environ.get("LUMERICAL_API_PATH")
    if env_path:
        path = _normalize_env_path(env_path).resolve()
        if path.is_file():
            return path
        raise FDTDMCPError(
            "LumapiNotFound",
            f"LUMERICAL_API_PATH does not point to lumapi.py: {path}",
            "Set LUMERICAL_API_PATH to the full lumapi.py path or its api\\python directory.",
        )

    candidates: list[Path] = []
    for pattern in WINDOWS_LUMAPI_PATTERNS:
        candidates.extend(Path(match) for match in glob.glob(pattern))

    existing = sorted((path.resolve() for path in candidates if path.is_file()), reverse=True)
    if existing:
        return existing[0]

    raise FDTDMCPError(
        "LumapiNotFound",
        "Could not find Ansys Lumerical lumapi.py in common Windows install paths.",
        "Set LUMERICAL_API_PATH, for example C:\\Program Files\\Ansys Inc\\vXXX\\Lumerical\\api\\python\\lumapi.py.",
    )


def load_lumapi() -> ModuleType:
    if "lumapi" in sys.modules:
        return sys.modules["lumapi"]

    path = find_lumapi_path()
    spec = importlib.util.spec_from_file_location("lumapi", path)
    if spec is None or spec.loader is None:
        raise FDTDMCPError(
            "LumapiImportError",
            f"Could not create an import spec for lumapi.py: {path}",
            "Confirm the Lumerical Python API installation is valid.",
        )

    module = importlib.util.module_from_spec(spec)
    sys.modules["lumapi"] = module
    try:
        spec.loader.exec_module(module)
    except Exception as exc:
        sys.modules.pop("lumapi", None)
        raise FDTDMCPError(
            "LumapiImportError",
            f"Failed to import lumapi.py from {path}: {exc}",
            "Use the Python version supported by your Lumerical installation and verify license setup.",
        ) from exc
    return module
