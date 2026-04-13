from pathlib import Path
import json
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
result_path = ROOT / "artifacts" / "green_h2_bop_compression_results.json"
csv_path = ROOT / "artifacts" / "green_h2_bop_compression_sweep.csv"
svg_path = ROOT / "figures" / "green_h2_bop_dwsim_mcp.svg"
valid_case = ROOT / "data" / "cases" / "hydrogen-compressor-valid-20to200bar.dwxmz"
negative_case = ROOT / "data" / "cases" / "hydrogen-compressor-negative-test.dwxmz"

r = json.loads(result_path.read_text(encoding="utf-8"))
checks = {}
checks["recorded_live_validation_pass"] = r["validation_pass"] is True
checks["official_mcp_tool_count"] = r["mcp_tool_count"] == 28
checks["four_scale_scenarios"] = [s["hydrogen_kg_day"] for s in r["scenarios"]] == [750, 1500, 3000, 6000]
checks["all_valid_scenarios_solve"] = all(s["solve_ok"] and s["solve_error_count"] == 0 and s["warning_count"] == 0 for s in r["scenarios"])
checks["physical_gates_all_pass"] = all(s["all_physical_gates_pass"] for s in r["scenarios"])
checks["mass_balance"] = all(abs(s["mass_balance_error_kg_s"]) < 1e-9 for s in r["scenarios"])
checks["reconciliation_within_5pct"] = max(abs(s["duty_relative_difference"]) for s in r["scenarios"]) < 0.05
checks["duty_monotonic"] = all(r["scenarios"][i]["dwsim_duty_kW"] < r["scenarios"][i+1]["dwsim_duty_kW"] for i in range(3))
checks["negative_solver_success_physics_failure"] = r["negative_case"]["solve_ok"] and not r["negative_case"]["all_physical_gates_pass"]
checks["case_files_preserved"] = valid_case.exists() and negative_case.exists()
checks["csv_present_nonempty"] = csv_path.exists() and csv_path.stat().st_size > 100
ET.parse(svg_path)
checks["svg_parses"] = True

failed = [k for k, v in checks.items() if not v]
for k, v in checks.items():
    print(f"{k}: {'PASS' if v else 'FAIL'}")
print(f"CHECKS={len(checks)} FAILURES={len(failed)}")
if failed:
    print("FAILED=" + ",".join(failed))
    raise SystemExit(1)
print("VALIDATION PASS: Green H2 BOP DWSIM-MCP evidence package")
