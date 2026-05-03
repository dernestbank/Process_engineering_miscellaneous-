import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from mini_feed import DesignBasis, calculate, capital_recovery_factor

class MiniFeedTests(unittest.TestCase):
    def setUp(self):
        self.basis = DesignBasis()
        self.results = calculate(self.basis)

    def test_hourly_hydrogen_rate(self):
        self.assertAlmostEqual(self.results["h2_kg_h"], 125.0, places=9)

    def test_electrolysis_stoichiometry(self):
        self.assertAlmostEqual(self.results["o2_byproduct_kg_h"] / self.results["h2_kg_h"], 8.0, places=9)
        self.assertAlmostEqual(self.results["stoich_water_kg_h"] / self.results["h2_kg_h"], 9.0, places=9)

    def test_energy_balance_positive(self):
        self.assertGreater(self.results["electrolyzer_system_power_kw"], self.results["h2_lhv_power_kw"])
        self.assertGreater(self.results["preliminary_heat_rejection_kw"], 0.0)

    def test_compressor_pressure_ratio_closure(self):
        r = self.results["compressor_stage_pressure_ratio"] ** self.basis.compressor_stages
        target = self.basis.h2_discharge_bar_abs / self.basis.h2_suction_bar_abs
        self.assertAlmostEqual(r, target, places=9)

    def test_water_pump_screen_is_positive(self):
        self.assertGreater(self.results["water_pump_design_flow_m3_h"], 0.0)
        self.assertGreater(self.results["water_pump_shaft_power_kw"], 0.0)

    def test_separator_screen_is_positive(self):
        self.assertGreater(self.results["separator_h2_gas_flow_m3_h"], 0.0)
        self.assertGreater(self.results["separator_screening_diameter_m"], 0.0)

    def test_capital_recovery_factor(self):
        self.assertAlmostEqual(capital_recovery_factor(0.08, 20), 0.1018522088, places=8)

    def test_screening_lcoh_is_positive(self):
        self.assertGreater(self.results["screening_lcoh_usd_kg"], 0.0)

    def test_invalid_availability_raises(self):
        with self.assertRaises(ValueError):
            calculate(DesignBasis(availability=1.2))

    def test_negative_heat_rejection_flags_nonphysical_sec(self):
        bad = calculate(DesignBasis(system_sec_kwh_per_kg=30.0))
        self.assertLess(bad["preliminary_heat_rejection_kw"], 0.0)

if __name__ == "__main__":
    unittest.main()
