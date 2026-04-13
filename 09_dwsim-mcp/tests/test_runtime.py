import csv
import pathlib
import sys
import unittest
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from dwsim_runtime import (
    environment_status,
    inspect_and_solve,
    run_stream_sweep,
    set_stream_property_and_solve,
)

CASE = pathlib.Path.home() / "AppData" / "Local" / "DWSIM" / "samples" / "Water Electrolyzer.dwxmz"

def pure_h2_mass_flow(stream):
    comp = {c.get("name"): c for c in stream.get("composition", []) if "name" in c}
    h2 = comp["Hydrogen"]
    return stream["mass_flow_kg_s"] * h2["mass_fraction"]

class DWSIMRuntimeIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.baseline = inspect_and_solve(CASE)
        cls.sweep = run_stream_sweep(
            CASE, "Water Feed", "temperature_K", [288.15, 298.15, 308.15, -1.0]
        )

    def test_environment_version(self):
        self.assertIn("9.0.3.0", environment_status()["version"])

    def test_baseline_solve_and_inventory(self):
        self.assertTrue(self.baseline["success"])
        self.assertEqual(self.baseline["solve_error_count"], 0)
        self.assertEqual(self.baseline["object_count"], 6)
        self.assertEqual(self.baseline["material_stream_count"], 3)
        self.assertEqual(self.baseline["energy_stream_count"], 1)

    def test_mass_balance_closes(self):
        self.assertLess(abs(self.baseline["mass_balance"]["relative_error"]), 1e-12)

    def test_baseline_h2_composition_is_extracted(self):
        h2rich = next(s for s in self.baseline["material_streams"] if s["tag"] == "H2-rich")
        comp = {c["name"]: c for c in h2rich["composition"]}
        self.assertIn("Hydrogen", comp)
        self.assertAlmostEqual(comp["Hydrogen"]["mole_fraction"], 0.968679022294416, places=12)
        self.assertGreater(pure_h2_mass_flow(h2rich), 0.0)

    def test_temperature_sweep_preserves_failed_case(self):
        self.assertEqual(self.sweep["scenario_count"], 4)
        self.assertEqual(self.sweep["success_count"], 3)
        self.assertEqual(self.sweep["failure_count"], 1)
        failed = [s for s in self.sweep["scenarios"] if not s["result"].get("success")]
        self.assertIn("ValueError", failed[0]["result"]["validation_or_runtime_error"])

    def test_temperature_sweep_purity_tradeoff(self):
        valid = [s["result"] for s in self.sweep["scenarios"] if s["result"].get("success")]
        purities = []
        pure_h2 = []
        powers = []
        for result in valid:
            stream = next(s for s in result["material_streams"] if s["tag"] == "H2-rich")
            comp = {c["name"]: c for c in stream["composition"]}
            purities.append(comp["Hydrogen"]["mole_fraction"])
            pure_h2.append(pure_h2_mass_flow(stream))
            powers.append(result["energy_streams"][0]["energy_flow_kw"])
        self.assertGreater(purities[0], purities[1])
        self.assertGreater(purities[1], purities[2])
        self.assertLess(max(pure_h2) - min(pure_h2), 1e-15)
        self.assertLess(max(powers) - min(powers), 1e-12)

    def test_source_case_is_not_overwritten(self):
        before = CASE.stat().st_mtime_ns
        set_stream_property_and_solve(CASE, "Water Feed", "temperature_K", 303.15)
        after = CASE.stat().st_mtime_ns
        self.assertEqual(before, after)

    def test_generated_artifacts(self):
        csv_path = ROOT / "artifacts" / "water_electrolyzer_temperature_sweep.csv"
        with csv_path.open(newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 4)
        self.assertEqual(sum(r["success"] == "True" for r in rows), 3)
        ET.parse(ROOT / "figures" / "water_electrolyzer_purity_sweep.svg")

if __name__ == "__main__":
    unittest.main(verbosity=2)
