from pathlib import Path
import csv
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from dwsim_runtime import environment_status, inspect_and_solve, run_stream_sweep

DWSIM_HOME = Path.home() / "AppData" / "Local" / "DWSIM"
CASE = DWSIM_HOME / "samples" / "Water Electrolyzer.dwxmz"

ART = ROOT / "artifacts"
FIG = ROOT / "figures"
ART.mkdir(exist_ok=True)
FIG.mkdir(exist_ok=True)

env = environment_status()
baseline = inspect_and_solve(CASE)
sweep = run_stream_sweep(
    CASE,
    "Water Feed",
    "temperature_K",
    [288.15, 298.15, 308.15, -1.0],
)

payload = {"environment": env, "baseline": baseline, "sweep": sweep}
(ART / "water_electrolyzer_demo.json").write_text(
    json.dumps(payload, indent=2), encoding="utf-8"
)

rows = []
for sc in sweep["scenarios"]:
    result = sc["result"]
    h2 = next(
        (s for s in result.get("material_streams", []) if s["tag"] == "H2-rich"),
        {},
    )
    power = next(iter(result.get("energy_streams", [])), {})
    comp = {c.get("name"): c for c in h2.get("composition", []) if "name" in c}
    h2_comp = comp.get("Hydrogen", {})
    total_h2_rich_mass = h2.get("mass_flow_kg_s", "")
    h2_mass_fraction = h2_comp.get("mass_fraction", "")
    pure_h2_mass_flow = (
        float(total_h2_rich_mass) * float(h2_mass_fraction)
        if total_h2_rich_mass != "" and h2_mass_fraction != ""
        else ""
    )
    rows.append(
        {
            "requested_water_feed_temperature_K": sc["requested_value"],
            "success": result.get("success", False),
            "solve_error_count": result.get("solve_error_count", ""),
            "h2_rich_mass_flow_kg_s": total_h2_rich_mass,
            "h2_rich_hydrogen_mole_fraction": h2_comp.get("mole_fraction", ""),
            "h2_rich_hydrogen_mass_fraction": h2_mass_fraction,
            "pure_h2_mass_flow_kg_s": pure_h2_mass_flow,
            "energy_flow_kw": power.get("energy_flow_kw", ""),
            "mass_balance_relative_error": result.get("mass_balance", {}).get("relative_error", ""),
            "error": result.get("validation_or_runtime_error", ""),
        }
    )

with (ART / "water_electrolyzer_temperature_sweep.csv").open(
    "w", newline="", encoding="utf-8"
) as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

valid = [r for r in rows if r["success"]]
if valid:
    y_values = [100.0 * float(r["h2_rich_hydrogen_mole_fraction"]) for r in valid]
    min_y = min(y_values) - 0.5
    max_y = max(y_values) + 0.5
    span = max(max_y - min_y, 1e-9)
    width, height = 1000, 600
    points = []
    for i, row in enumerate(valid):
        x = 120 + i * (700 / max(len(valid) - 1, 1))
        y = 470 - (100.0 * float(row["h2_rich_hydrogen_mole_fraction"]) - min_y) / span * 280
        points.append((x, y, row))
    poly = " ".join(f"{x:.1f},{y:.1f}" for x, y, _ in points)
    labels = "\n".join(
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="none" stroke="black" stroke-width="2"/>'
        f'<text x="{x-35:.1f}" y="520" font-size="16">{row["requested_water_feed_temperature_K"]:.2f} K</text>'
        f'<text x="{x-45:.1f}" y="{y-18:.1f}" font-size="15">{100.0*float(row["h2_rich_hydrogen_mole_fraction"]):.2f}% H2</text>'
        for x, y, row in points
    )
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">
<text x="50" y="45" font-family="Arial" font-size="30" font-weight="bold">DWSIM Water Electrolyzer — Product Purity Sweep</text>
<text x="50" y="78" font-family="Arial" font-size="16">Real DWSIM 9.0.3 Automation3 runs; source sample reloaded for every scenario; energy stream fixed at 0.60787 kW</text>
<line x1="100" y1="470" x2="880" y2="470" stroke="black" stroke-width="2"/>
<line x1="100" y1="150" x2="100" y2="470" stroke="black" stroke-width="2"/>
<polyline points="{poly}" fill="none" stroke="black" stroke-width="3"/>
{labels}
<text x="350" y="565" font-family="Arial" font-size="18">Water Feed Temperature</text>
<text x="20" y="315" font-family="Arial" font-size="18" transform="rotate(-90 20 315)">H2-rich Hydrogen Mole Fraction (%)</text>
<text x="50" y="590" font-family="Arial" font-size="13">One deliberately invalid -1 K scenario is retained in CSV/JSON as a validation failure and is excluded from the plot.</text>
</svg>"""
    (FIG / "water_electrolyzer_purity_sweep.svg").write_text(svg, encoding="utf-8")

print(json.dumps({
    "environment": env,
    "baseline_success": baseline["success"],
    "baseline_object_count": baseline["object_count"],
    "baseline_mass_balance_relative_error": baseline.get("mass_balance", {}).get("relative_error"),
    "sweep_success_count": sweep["success_count"],
    "sweep_failure_count": sweep["failure_count"],
    "rows": rows,
}, indent=2))
