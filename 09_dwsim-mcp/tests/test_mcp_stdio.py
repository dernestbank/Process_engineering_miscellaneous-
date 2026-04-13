import asyncio
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parents[1]
PYTHON = ROOT / ".venv" / "Scripts" / "python.exe"
SERVER = ROOT / "src" / "server.py"
CASE = Path.home() / "AppData" / "Local" / "DWSIM" / "samples" / "Water Electrolyzer.dwxmz"

async def main():
    params = StdioServerParameters(
        command=str(PYTHON),
        args=[str(SERVER)],
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            names = sorted(t.name for t in tools.tools)
            assert names == sorted([
                "dwsim_environment",
                "inspect_solve_flowsheet",
                "set_stream_input_and_solve",
                "sweep_stream_input",
            ])

            result = await session.call_tool(
                "inspect_solve_flowsheet",
                {"flowsheet_path": str(CASE)},
            )
            assert not result.is_error
            data = result.structured_content
            assert data is not None
            assert data["success"] is True
            assert data["solve_error_count"] == 0
            assert data["object_count"] == 6
            assert abs(data["mass_balance"]["relative_error"]) < 1e-12

            print("STDIO_TOOL_COUNT=" + str(len(names)))
            print("STDIO_SOLVE_SUCCESS=True")
            print("STDIO_MASS_BALANCE_REL_ERROR=" + str(data["mass_balance"]["relative_error"]))
            print("STDIO_PROTOCOL_VALIDATION=True")

asyncio.run(main())
