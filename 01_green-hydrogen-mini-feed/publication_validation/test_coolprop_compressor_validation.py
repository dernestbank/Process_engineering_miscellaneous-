from pathlib import Path
import json
import math
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from coolprop_compressor_validation import validate_actual_basis

class TestCoolPropActualBasis(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = validate_actual_basis()

    def test_version_is_pinned_major_minor(self):
        self.assertEqual(self.r["tool"]["CoolProp_version"], "8.0.0")

    def test_three_stage_pressure_target_closes(self):
        self.assertEqual(len(self.r["stages"]), 3)
        self.assertAlmostEqual(self.r["summary"]["final_pressure_bar"], 351.0, places=8)
        self.assertAlmostEqual(self.r["summary"]["pressure_target_error_bar"], 0.0, places=8)

    def test_stage_ratios_equal_and_positive(self):
        ratios=[s["pressure_ratio"] for s in self.r["stages"]]
        self.assertTrue(all(x > 1.0 for x in ratios))
        self.assertLess(max(ratios)-min(ratios), 1e-10)

    def test_states_remain_single_phase_above_hydrogen_critical_temperature(self):
        # CoolProp labels H2 at these T/P states as supercritical, not plain "gas".
        # The physical gate is therefore: T > Tcrit and no liquid/two-phase states.
        self.assertLess(self.r["tool"]["critical_temperature_K"], 40.0)
        self.assertTrue(self.r["summary"]["all_states_above_critical_temperature"])
        self.assertTrue(self.r["summary"]["no_liquid_or_two_phase_states"])
        self.assertTrue(self.r["summary"]["all_stage_work_positive"])
        self.assertTrue(self.r["summary"]["all_intercooler_duty_positive"])

    def test_realfluid_result_is_close_to_simple_screen(self):
        # Publication validation criterion declared before seeing result.
        # A <=10% difference is accepted for the simplified constant-k screen
        # against a real-fluid property model on the exact same staging basis.
        rel=abs(self.r["summary"]["relative_difference_coolprop_vs_minifeed"])
        self.assertLess(rel, 0.10)

    def test_compressibility_factor_is_finite_and_positive(self):
        for s in self.r["stages"]:
            self.assertTrue(math.isfinite(s["inlet_Z"]) and s["inlet_Z"] > 0)
            self.assertTrue(math.isfinite(s["outlet_Z"]) and s["outlet_Z"] > 0)

if __name__ == "__main__":
    unittest.main()
