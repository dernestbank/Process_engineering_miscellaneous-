from __future__ import annotations

import csv
import json
import math
from pathlib import Path

from src.server import _invoke

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "artifacts"
ART.mkdir(exist_ok=True)

version = _invoke("version")
inspect = _invoke("inspect")
run = _invoke("run", PanelArea=5.0, WaterFeed=0.01)
sweep = _invoke("sweep", Areas="2.5,5,10")
negative = _invoke("negative-write")

(ART / "verified_environment.json").write_text(
    json.dumps(version, indent=2), encoding="utf-8"
)
(ART / "flowsheet_inventory.json").write_text(
    json.dumps(inspect, indent=2), encoding="utf-8"
)
(ART / "baseline_run.json").write_text(json.dumps(run, indent=2), encoding="utf-8")
(ART / "negative_write.json").write_text(
    json.dumps(negative, indent=2), encoding="utf-8"
)

rows = sweep["rows"]
with (ART / "panel_area_sweep.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

power_per_area = [r["power_kW"] / r["panel_area_m2"] for r in rows]
h2_per_power = [r["h2_kg_s"] / r["power_kW"] for r in rows]
reconciliation = {
    "max_abs_mass_balance_residual_kg_s": max(
        abs(r["mass_balance_residual_kg_s"]) for r in rows
    ),
    "power_per_area_mean_kW_m2": sum(power_per_area) / len(power_per_area),
    "power_per_area_spread_pct": 100
    * (max(power_per_area) - min(power_per_area))
    / (sum(power_per_area) / len(power_per_area)),
    "h2_per_power_mean_kg_s_per_kW": sum(h2_per_power) / len(h2_per_power),
    "h2_per_power_spread_pct": 100
    * (max(h2_per_power) - min(h2_per_power))
    / (sum(h2_per_power) / len(h2_per_power)),
}
(ART / "engineering_reconciliation.json").write_text(
    json.dumps(reconciliation, indent=2), encoding="utf-8"
)

max_p = max(r["power_kW"] for r in rows)
max_h = max(r["h2_kg_s"] for r in rows)
svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="1050" height="620" viewBox="0 0 1050 620">',
    '<rect width="1050" height="620" fill="white"/>',
    '<text x="40" y="42" font-family="Arial" font-size="25" font-weight="bold">DWSIM-MCP: verified water-electrolyzer sweep</text>',
    '<text x="40" y="72" font-family="Arial" font-size="14">DWSIM 9.0.3 Automation3; live MCP tool calls; bundled Water Electrolyzer sample</text>',
    '<text x="40" y="112" font-family="Arial" font-size="16" font-weight="bold">Panel area → generated power</text>',
]
for i, r in enumerate(rows):
    y = 145 + i * 70
    w = 520 * r["power_kW"] / max_p
    svg.append(f'<text x="40" y="{y+22}" font-family="Arial" font-size="14">{r["panel_area_m2"]:.1f} m²</text>')
    svg.append(f'<rect x="150" y="{y}" width="{w:.1f}" height="28" fill="#4b7bec"/>')
    svg.append(f'<text x="{165+w:.1f}" y="{y+20}" font-family="Arial" font-size="13">{r["power_kW"]:.6f} kW</text>')
svg += [
    '<text x="40" y="380" font-family="Arial" font-size="16" font-weight="bold">Panel area → H₂ production</text>',
]
for i, r in enumerate(rows):
    y = 410 + i * 55
    w = 520 * r["h2_kg_s"] / max_h
    svg.append(f'<text x="40" y="{y+20}" font-family="Arial" font-size="14">{r["panel_area_m2"]:.1f} m²</text>')
    svg.append(f'<rect x="150" y="{y}" width="{w:.1f}" height="26" fill="#20bf6b"/>')
    svg.append(f'<text x="{165+w:.1f}" y="{y+19}" font-family="Arial" font-size="13">{r["h2_kg_s"]:.9f} kg/s</text>')
svg += [
    f'<text x="40" y="585" font-family="Arial" font-size="12">Max mass-balance residual across sweep: {reconciliation["max_abs_mass_balance_residual_kg_s"]:.3e} kg/s. Displayed-but-nonwritable Cell Voltage write was rejected by DWSIM.</text>',
    '</svg>',
]
(ART / "dwsim_mcp_demo.svg").write_text("\n".join(svg), encoding="utf-8")

trace = {
    "tools_exercised": [
        "dwsim_version",
        "inspect_flowsheet",
        "run_water_electrolyzer_case",
        "sweep_solar_panel_area",
        "verify_rejected_write",
    ],
    "baseline": run,
    "sweep": sweep,
    "negative_write": negative,
    "reconciliation": reconciliation,
}
(ART / "demo_trace.json").write_text(json.dumps(trace, indent=2), encoding="utf-8")
print(json.dumps(reconciliation, indent=2))
