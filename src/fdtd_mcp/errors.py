"""Shared error and response helpers."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class FDTDMCPError(Exception):
    """Typed exception converted into a structured MCP response."""

    error_type: str
    message: str
    hint: str | None = None

    def __str__(self) -> str:
        return self.message


def ok(**payload: Any) -> dict[str, Any]:
    return {"ok": True, **payload}


def fail(error: Exception) -> dict[str, Any]:
    if isinstance(error, FDTDMCPError):
        return {
            "ok": False,
            "error_type": error.error_type,
            "message": error.message,
            "hint": error.hint,
        }

    return {
        "ok": False,
        "error_type": error.__class__.__name__,
        "message": str(error),
        "hint": "Check the FDTD session state, input paths, and Lumerical script syntax.",
    }
