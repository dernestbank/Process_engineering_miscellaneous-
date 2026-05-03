import csv
import pathlib
import xml.etree.ElementTree as ET
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]

class ArtifactTests(unittest.TestCase):
    def test_validated_summary_contains_required_metrics(self):
        path = ROOT / "artifacts" / "validated_summary.csv"
        with path.open(newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        metrics = {row["metric"] for row in rows}
        required = {
            "h2_kg_h",
            "electrolyzer_system_power_kw",
            "compressor_shaft_power_kw",
            "water_pump_design_flow_m3_h",
            "separator_screening_diameter_m",
            "screening_lcoh_usd_kg",
        }
        self.assertTrue(required.issubset(metrics))

    def test_tea_sensitivity_grid_and_direction(self):
        path = ROOT / "artifacts" / "tea_sensitivity.csv"
        with path.open(newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 9)
        keyed = {
            (float(r["electricity_usd_kwh"]), float(r["uninstalled_system_capex_usd_kw"])):
            float(r["screening_lcoh_usd_kg"])
            for r in rows
        }
        self.assertLess(keyed[(0.03, 250.0)], keyed[(0.07, 250.0)])
        self.assertLess(keyed[(0.03, 250.0)], keyed[(0.03, 1000.0)])

    def test_summary_svg_is_parseable(self):
        ET.parse(ROOT / "figures" / "mini_feed_summary.svg")

    def test_pid_svg_is_parseable(self):
        ET.parse(ROOT / "figures" / "pid_h2_separator_compression.svg")

if __name__ == "__main__":
    unittest.main()
