"""FDTD MCP Server entry point."""

from __future__ import annotations

import json

from mcp.server.fastmcp import FastMCP

from .paths import list_workspace_files
from .session_manager import SESSION
from .tools import register_all_tools

mcp = FastMCP(
    "FDTD MCP",
    instructions=(
        "Use this server to automate a local Ansys Lumerical FDTD GUI session. "
        "Call fdtd_start before project, script, object, run, or result tools. "
        "All file paths must stay under FDTD_WORKSPACE. Tools that evaluate "
        "Lumerical script or run simulations can consume license time and should "
        "be used deliberately."
    ),
)
register_all_tools(mcp)


@mcp.resource("fdtd://session/status")
def session_status_resource() -> str:
    return json.dumps(SESSION.status(), indent=2)


@mcp.resource("fdtd://workspace/files")
def workspace_files_resource() -> str:
    return json.dumps({"files": list_workspace_files()}, indent=2)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
