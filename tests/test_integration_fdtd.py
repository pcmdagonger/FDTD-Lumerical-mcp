from __future__ import annotations

import asyncio
import os
import sys

import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


@pytest.mark.integration
@pytest.mark.skipif(
    os.environ.get("FDTD_INTEGRATION") != "1",
    reason="Set FDTD_INTEGRATION=1 to use a real Lumerical license.",
)
def test_real_fdtd_mcp_round_trip() -> None:
    async def run_smoke() -> None:
        params = StdioServerParameters(
            command=sys.executable,
            args=["-m", "fdtd_mcp.server"],
            env=os.environ.copy(),
        )
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                tools = await session.list_tools()
                assert len(tools.tools) == 15

                started = await session.call_tool("fdtd_start", {"hide": True})
                assert not started.isError
                try:
                    result = await session.call_tool(
                        "script_eval",
                        {
                            "code": "mcp_integration_smoke = 6*7;",
                            "return_vars": ["mcp_integration_smoke"],
                        },
                    )
                    assert not result.isError
                    assert result.structuredContent["script"]["return_vars"]["mcp_integration_smoke"] == 42.0
                finally:
                    closed = await session.call_tool("fdtd_close", {})
                    assert not closed.isError

    asyncio.run(run_smoke())
