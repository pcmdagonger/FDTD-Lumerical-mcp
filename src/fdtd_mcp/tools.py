"""FDTD MCP tool registration."""

from __future__ import annotations

from typing import Any

from .errors import fail, ok
from .session_manager import SESSION


def register_all_tools(mcp: Any) -> None:
    @mcp.tool()
    async def fdtd_start(project_path: str | None = None, hide: bool = False) -> dict[str, Any]:
        """Start a local Ansys Lumerical FDTD GUI session."""
        try:
            return ok(status=SESSION.start(project_path=project_path, hide=hide))
        except Exception as exc:
            return fail(exc)

    @mcp.tool()
    async def fdtd_close() -> dict[str, Any]:
        """Close the active FDTD session."""
        try:
            return ok(status=SESSION.close())
        except Exception as exc:
            return fail(exc)

    @mcp.tool()
    async def fdtd_status() -> dict[str, Any]:
        """Return FDTD MCP session status."""
        try:
            return ok(status=SESSION.status())
        except Exception as exc:
            return fail(exc)

    @mcp.tool()
    async def project_new() -> dict[str, Any]:
        """Create a new blank FDTD project in the active session."""
        try:
            return ok(project=SESSION.new_project())
        except Exception as exc:
            return fail(exc)

    @mcp.tool()
    async def project_load(path: str) -> dict[str, Any]:
        """Load an .fsp project from FDTD_WORKSPACE."""
        try:
            return ok(project=SESSION.load_project(path))
        except Exception as exc:
            return fail(exc)

    @mcp.tool()
    async def project_save(path: str | None = None) -> dict[str, Any]:
        """Save the active FDTD project under FDTD_WORKSPACE."""
        try:
            return ok(project=SESSION.save_project(path))
        except Exception as exc:
            return fail(exc)

    @mcp.tool()
    async def script_eval(code: str, return_vars: list[str] | None = None) -> dict[str, Any]:
        """Evaluate Lumerical script code in the active FDTD session."""
        try:
            return ok(script=SESSION.eval_script(code, return_vars))
        except Exception as exc:
            return fail(exc)

    @mcp.tool()
    async def script_run_file(path: str, return_vars: list[str] | None = None) -> dict[str, Any]:
        """Run a Lumerical script file from FDTD_WORKSPACE."""
        try:
            return ok(script=SESSION.run_script_file(path, return_vars))
        except Exception as exc:
            return fail(exc)

    @mcp.tool()
    async def object_add(command: str, properties: dict[str, Any] | None = None) -> dict[str, Any]:
        """Create an FDTD object with a Lumerical add* command."""
        try:
            return ok(object=SESSION.add_object(command, properties))
        except Exception as exc:
            return fail(exc)

    @mcp.tool()
    async def object_set(name: str, properties: dict[str, Any]) -> dict[str, Any]:
        """Set properties on a named FDTD object."""
        try:
            return ok(object=SESSION.set_object(name, properties))
        except Exception as exc:
            return fail(exc)

    @mcp.tool()
    async def object_get(name: str, properties: list[str] | None = None) -> dict[str, Any]:
        """Read selected properties from a named FDTD object."""
        try:
            return ok(object=SESSION.get_object(name, properties))
        except Exception as exc:
            return fail(exc)

    @mcp.tool()
    async def object_delete(name: str) -> dict[str, Any]:
        """Delete a named FDTD object."""
        try:
            return ok(object=SESSION.delete_object(name))
        except Exception as exc:
            return fail(exc)

    @mcp.tool()
    async def fdtd_run() -> dict[str, Any]:
        """Run the active FDTD simulation."""
        try:
            return ok(run=SESSION.run())
        except Exception as exc:
            return fail(exc)

    @mcp.tool()
    async def result_get(object_name: str, result_name: str) -> dict[str, Any]:
        """Read a result dataset from a named FDTD object."""
        try:
            return ok(result=SESSION.get_result(object_name, result_name))
        except Exception as exc:
            return fail(exc)

    @mcp.tool()
    async def data_export(path: str, script: str | None = None) -> dict[str, Any]:
        """Export data to FDTD_WORKSPACE, optionally using a Lumerical script."""
        try:
            return ok(export=SESSION.export_data(path, script))
        except Exception as exc:
            return fail(exc)
