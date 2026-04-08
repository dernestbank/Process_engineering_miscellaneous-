from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

from mcp.server.mcpserver import MCPServer

ROOT = Path(__file__).resolve().parents[1]
BRIDGE = ROOT / "src" / "dwsim_bridge.ps1"
DEFAULT_FLOWSHEET = r"C:\Users\derne\AppData\Local\DWSIM\samples\Water Electrolyzer.dwxmz"

mcp = MCPServer("DWSIM Engineering Automation")

def _invoke(operation: str, **kwargs: Any) -> dict[str, Any]:
    cmd = [
        "powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass",
        "-File", str(BRIDGE), "-Operation", operation,
    ]
    for key, value in kwargs.items():
        if value is None:
            continue
        cmd.extend([f"-{key}", str(value)])
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or proc.stdout.strip())
    lines = [x.strip() for x in proc.stdout.splitlines() if x.strip()]
    if not lines:
        raise RuntimeError("DWSIM bridge returned no JSON")
    try:
        return json.loads(lines[-1])
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Could not parse DWSIM bridge output: {lines[-1]}") from exc

@mcp.tool()
def dwsim_version() -> dict[str, Any]:
    """Return the verified local DWSIM version and automation interface."""
    return _invoke("version")

@mcp.tool()
def inspect_flowsheet(flowsheet: str = DEFAULT_FLOWSHEET) -> dict[str, Any]:
    """Load a DWSIM flowsheet and enumerate simulation objects without modifying it."""
    return _invoke("inspect", Flowsheet=flowsheet)

@mcp.tool()
def run_water_electrolyzer_case(
    panel_area_m2: float = 5.0,
    water_feed_kg_s: float = 0.01,
    flowsheet: str = DEFAULT_FLOWSHEET,
) -> dict[str, Any]:
    """Run the verified DWSIM water-electrolyzer sample with validated writable inputs."""
    if panel_area_m2 <= 0:
        raise ValueError("panel_area_m2 must be positive")
    if water_feed_kg_s <= 0:
        raise ValueError("water_feed_kg_s must be positive")
    return _invoke(
        "run", Flowsheet=flowsheet, PanelArea=panel_area_m2, WaterFeed=water_feed_kg_s
    )

@mcp.tool()
def sweep_solar_panel_area(
    areas_m2: list[float],
    flowsheet: str = DEFAULT_FLOWSHEET,
) -> dict[str, Any]:
    """Run a DWSIM sensitivity sweep over writable solar-panel area."""
    if not areas_m2 or any(x <= 0 for x in areas_m2):
        raise ValueError("areas_m2 must contain positive values")
    return _invoke("sweep", Flowsheet=flowsheet, Areas=",".join(map(str, areas_m2)))

@mcp.tool()
def verify_rejected_write(flowsheet: str = DEFAULT_FLOWSHEET) -> dict[str, Any]:
    """Demonstrate that a displayed but non-writable electrolyzer property is rejected."""
    return _invoke("negative-write", Flowsheet=flowsheet)

def main() -> None:
    mcp.run()

if __name__ == "__main__":
    main()
