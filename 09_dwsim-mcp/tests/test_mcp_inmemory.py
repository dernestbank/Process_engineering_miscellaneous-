import asyncio
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from mcp import Client
from server import mcp

CASE = Path.home() / "AppData" / "Local" / "DWSIM" / "samples" / "Water Electrolyzer.dwxmz"

async def main():
    async with Client(mcp) as client:
        tools = await client.list_tools()
        names = sorted(t.name for t in tools.tools)
        expected = sorted([
            "dwsim_environment",
            "inspect_solve_flowsheet",
            "set_stream_input_and_solve",
            "sweep_stream_input",
        ])
        assert names == expected, (names, expected)

        env = await client.call_tool("dwsim_environment", {})
        env_data = env.structured_content
        assert env_data is not None
        assert "9.0.3.0" in env_data["version"]

        solved = await client.call_tool(
            "inspect_solve_flowsheet",
            {"flowsheet_path": str(CASE)},
        )
        solved_data = solved.structured_content
        assert solved_data is not None
        assert solved_data["success"] is True
        assert solved_data["solve_error_count"] == 0
        assert solved_data["object_count"] == 6
        assert solved_data["material_stream_count"] == 3
        assert abs(solved_data["mass_balance"]["relative_error"]) < 1e-12

        sweep = await client.call_tool(
            "sweep_stream_input",
            {
                "flowsheet_path": str(CASE),
                "stream_tag": "Water Feed",
                "property_name": "temperature_K",
                "values": [288.15, 298.15, 308.15, -1.0],
            },
        )
        sweep_data = sweep.structured_content
        assert sweep_data is not None
        assert sweep_data["scenario_count"] == 4
        assert sweep_data["success_count"] == 3
        assert sweep_data["failure_count"] == 1

        print("MCP_TOOLS=" + ",".join(names))
        print("MCP_ENV_VERSION=" + env_data["version"])
        print("MCP_SOLVE_SUCCESS=True")
        print("MCP_SOLVE_OBJECTS=6")
        print("MCP_SWEEP_SUCCESS_COUNT=3")
        print("MCP_SWEEP_FAILURE_COUNT=1")
        print("MCP_INMEMORY_PROTOCOL_VALIDATION=True")

asyncio.run(main())
