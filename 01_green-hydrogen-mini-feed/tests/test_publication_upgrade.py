import json
import math
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from publication_upgrade import (
    LifecycleCase,
    lifecycle_lcoh,
    dwsim_compressor_crosscheck,
    original_compressor_sanity,
    target_component_decomposition,
    one_at_a_time_sensitivity,
    bounded_sensitivity,
    doe_cases,
    incremental_sec_from_age,
    KWH_PER_KG_PER_V,
)

class TestPublicationUpgrade(unittest.TestCase):
    def test_faraday_voltage_to_sec_factor(self):
        self.assertAlmostEqual(KWH_PER_KG_PER_V, 26.590354, places=5)
        self.assertAlmostEqual(
            incremental_sec_from_age(4.8, 40_000),
            0.192 * KWH_PER_KG_PER_V,
            places=8,
        )

    def test_discounted_model_closes_to_original_when_no_replacements_or_degradation(self):
        from mini_feed import calculate, DesignBasis
        base = calculate(DesignBasis())
        c = LifecycleCase(
            "closure", 51.0, 250.0, 0.0, 1e12, 0.0,
            electricity_price_usd_kwh=0.03,
        )
        out = lifecycle_lcoh(c)
        rel = abs(out["discounted_lifecycle_lcoh_usd_kg"] - base["screening_lcoh_usd_kg"]) / base["screening_lcoh_usd_kg"]
        self.assertLess(rel, 1e-12)

    def test_original_compressor_exceeds_same_basis_isothermal_minimum(self):
        x = original_compressor_sanity()
        self.assertGreater(x["modeled_specific_kwh_kg"], x["ideal_isothermal_lower_bound_kwh_kg"])
        self.assertGreater(x["modeled_to_isothermal_ratio"], 1.0)
        self.assertLess(x["modeled_to_isothermal_ratio"], 2.0)

    def test_dwsim_matched_basis_crosscheck(self):
        x = dwsim_compressor_crosscheck()
        self.assertTrue(x["dwsim_physical_gates_pass"])
        self.assertLess(abs(x["mini_feed_vs_dwsim_relative_diff"]), 0.05)
        self.assertLess(abs(x["dwsim_vs_nist_relative_diff"]), 0.05)

    def test_doe_scenario_ordering_at_fixed_power_price(self):
        vals = {}
        for c in doe_cases(0.03, "constant_production"):
            vals[c.name] = lifecycle_lcoh(c)["discounted_lifecycle_lcoh_usd_kg"]
        self.assertGreater(vals["DOE_2022_status"], vals["DOE_2026_target"])
        self.assertGreater(vals["DOE_2026_target"], vals["DOE_ultimate"])

    def test_higher_electricity_price_increases_lcoh(self):
        for name in ("DOE_2022_status", "DOE_2026_target", "DOE_ultimate"):
            low = next(c for c in doe_cases(0.03) if c.name == name)
            high = next(c for c in doe_cases(0.07) if c.name == name)
            self.assertGreater(
                lifecycle_lcoh(high)["discounted_lifecycle_lcoh_usd_kg"],
                lifecycle_lcoh(low)["discounted_lifecycle_lcoh_usd_kg"],
            )

    def test_target_component_decomposition_is_monotonic(self):
        x = target_component_decomposition(0.03)
        self.assertGreater(x["replacement_only_lcoh_usd_kg"], x["baseline_lcoh_usd_kg"])
        self.assertGreater(x["replacement_plus_degradation_lcoh_usd_kg"], x["replacement_only_lcoh_usd_kg"])
        self.assertAlmostEqual(
            x["combined_adder_usd_kg"],
            x["replacement_adder_usd_kg"] + x["degradation_adder_usd_kg"],
            places=12,
        )

    def test_degradation_increases_cost_vs_same_no_degradation_case(self):
        c = next(c for c in doe_cases(0.03) if c.name == "DOE_2026_target")
        no_deg = LifecycleCase(
            "no_deg",
            c.system_sec_kwh_per_kg,
            c.system_capex_usd_kw,
            c.stack_capex_usd_kw,
            c.stack_lifetime_h,
            0.0,
            electricity_price_usd_kwh=c.electricity_price_usd_kwh,
        )
        self.assertGreater(
            lifecycle_lcoh(c)["discounted_lifecycle_lcoh_usd_kg"],
            lifecycle_lcoh(no_deg)["discounted_lifecycle_lcoh_usd_kg"],
        )

    def test_fixed_power_boundary_is_not_more_optimistic_than_constant_production(self):
        for c in doe_cases(0.05, "constant_production"):
            fixed = LifecycleCase(**{**c.__dict__, "degradation_mode": "fixed_power"})
            a = lifecycle_lcoh(c)["discounted_lifecycle_lcoh_usd_kg"]
            b = lifecycle_lcoh(fixed)["discounted_lifecycle_lcoh_usd_kg"]
            self.assertGreaterEqual(b + 1e-12, a)

    def test_invalid_lifecycle_inputs_rejected(self):
        with self.assertRaises(ValueError):
            lifecycle_lcoh(LifecycleCase("bad", 0, 250, 100, 80000, 2.3))
        with self.assertRaises(ValueError):
            lifecycle_lcoh(LifecycleCase("bad", 51, 250, 100, -1, 2.3))
        with self.assertRaises(ValueError):
            lifecycle_lcoh(LifecycleCase("bad", 51, 250, 100, 80000, -0.1))

    def test_one_at_a_time_sensitivity_has_expected_direction(self):
        rows = {r["parameter"]: r for r in one_at_a_time_sensitivity()}
        self.assertGreater(rows["electricity_price_usd_kwh"]["high_lcoh_usd_kg"], rows["electricity_price_usd_kwh"]["low_lcoh_usd_kg"])
        self.assertGreater(rows["system_capex_usd_kw"]["high_lcoh_usd_kg"], rows["system_capex_usd_kw"]["low_lcoh_usd_kg"])
        self.assertGreater(rows["degradation_mv_per_kh"]["high_lcoh_usd_kg"], rows["degradation_mv_per_kh"]["low_lcoh_usd_kg"])
        self.assertLess(rows["stack_lifetime_h"]["high_lcoh_usd_kg"], rows["stack_lifetime_h"]["low_lcoh_usd_kg"])

    def test_lhs_is_seeded_and_bounded(self):
        bounds1, rows1 = bounded_sensitivity(50)
        bounds2, rows2 = bounded_sensitivity(50)
        self.assertEqual(bounds1, bounds2)
        self.assertEqual(rows1, rows2)
        for row in rows1:
            self.assertGreater(row["lcoh_usd_kg"], 0)
            for key, (lo, hi) in bounds1.items():
                self.assertGreaterEqual(row[key], lo)
                self.assertLessEqual(row[key], hi)

    def test_publication_artifact_contains_required_sections(self):
        p = json.loads((ROOT / "artifacts" / "publication_upgrade_summary.json").read_text())
        self.assertIn("method_closure", p)
        self.assertIn("dwsim_cross_validation", p)
        self.assertIn("doe_scenario_rows", p)
        self.assertIn("bounded_sensitivity_summary", p)
        self.assertEqual(p["bounded_sensitivity_summary"]["samples"], 2000)
        self.assertIn("not a calibrated probability distribution", p["bounded_sensitivity_summary"]["classification"])

if __name__ == "__main__":
    unittest.main()
