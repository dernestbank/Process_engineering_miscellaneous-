import sys
from pathlib import Path

import anyio
from mcp import Client

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.server import mcp

async def main():
    async with Client(mcp) as client:
        listed = await client.list_tools()
        names = sorted(t.name for t in listed.tools)
        print("TOOLS=" + ",".join(names))
        version = await client.call_tool("dwsim_version", {})
        print("VERSION_CALL=" + str(version.structured_content))
        inspect = await client.call_tool("inspect_flowsheet", {})
        print("INSPECT_CALL=" + str(inspect.structured_content))
        run = await client.call_tool(
            "run_water_electrolyzer_case",
            {"panel_area_m2":5.0,"water_feed_kg_s":0.01},
        )
        print("RUN_CALL=" + str(run.structured_content))
        sweep = await client.call_tool(
            "sweep_solar_panel_area",
            {"areas_m2":[2.5,5.0,10.0]},
        )
        print("SWEEP_CALL=" + str(sweep.structured_content))
        rejected = await client.call_tool("verify_rejected_write", {})
        print("NEGATIVE_CALL=" + str(rejected.structured_content))

anyio.run(main)
