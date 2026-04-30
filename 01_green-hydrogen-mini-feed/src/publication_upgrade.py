from __future__ import annotations

from dataclasses import dataclass, replace, asdict
from pathlib import Path
import csv
import json
import math
import random
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from mini_feed import DesignBasis, calculate

# Ideal Faradaic electricity per cell volt, independently used only to convert
# voltage degradation to an incremental cell-energy term.
F_C_PER_MOL = 96485.33212
H2_KG_PER_MOL = 0.00201588
KWH_PER_KG_PER_V = 2.0 * F_C_PER_MOL / (3.6e6 * H2_KG_PER_MOL)

@dataclass(frozen=True)
class LifecycleCase:
    name: str
    system_sec_kwh_per_kg: float
    system_capex_usd_kw: float
    stack_capex_usd_kw: float
    stack_lifetime_h: float
    degradation_mv_per_kh: float
    electricity_price_usd_kwh: float = 0.03
    availability: float = 0.90
    installation_factor: float = 1.80
    fixed_om_fraction: float = 0.02
    water_price_usd_m3: float = 2.0
    discount_rate: float = 0.08
    project_life_y: int = 20
    degradation_mode: str = "constant_production"

    def validate(self):
        if self.system_sec_kwh_per_kg <= 0:
            raise ValueError("SEC must be positive")
        if self.system_capex_usd_kw <= 0 or self.stack_capex_usd_kw < 0:
            raise ValueError("CAPEX must be nonnegative and system CAPEX positive")
        if self.stack_lifetime_h <= 0:
            raise ValueError("stack lifetime must be positive")
        if self.degradation_mv_per_kh < 0:
            raise ValueError("degradation rate cannot be negative")
        if not 0 < self.availability <= 1:
            raise ValueError("availability must be in (0,1]")
        if self.degradation_mode not in {"constant_production", "fixed_power"}:
            raise ValueError("unsupported degradation mode")


def discount(value: float, rate: float, year_fraction: float) -> float:
    return value / ((1.0 + rate) ** year_fraction)


def incremental_sec_from_age(degradation_mv_per_kh: float, stack_age_h: float) -> float:
    # mV / 1000 h -> V at a given age.
    delta_v = degradation_mv_per_kh * stack_age_h / 1_000_000.0
    return delta_v * KWH_PER_KG_PER_V


def lifecycle_lcoh(case: LifecycleCase, basis: DesignBasis = DesignBasis()) -> dict:
    case.validate()
    basis = replace(
        basis,
        system_sec_kwh_per_kg=case.system_sec_kwh_per_kg,
        availability=case.availability,
        electrolyzer_system_capex_usd_kw=case.system_capex_usd_kw,
        installation_factor=case.installation_factor,
        fixed_om_fraction_installed_capex=case.fixed_om_fraction,
        electricity_price_usd_kwh=case.electricity_price_usd_kwh,
        water_price_usd_m3=case.water_price_usd_m3,
        discount_rate=case.discount_rate,
        project_life_years=case.project_life_y,
    )
    base = calculate(basis)
    h2_nameplate_kg_h = base["h2_kg_h"]
    annual_operating_h = 8760.0 * case.availability
    rated_electrolyzer_kw = h2_nameplate_kg_h * case.system_sec_kwh_per_kg
    installed_system_capex = rated_electrolyzer_kw * case.system_capex_usd_kw * case.installation_factor
    stack_replacement_cost = rated_electrolyzer_kw * case.stack_capex_usd_kw
    comp_kwh_kg = base["compressor_specific_kwh_kg"]
    pump_kwh_kg = base["water_pump_shaft_power_kw"] / h2_nameplate_kg_h
    water_m3_kg = basis.water_stoich_kg_per_kg_h2 * basis.water_makeup_factor / basis.water_density_kg_m3

    pv_cost = installed_system_capex
    pv_h2 = 0.0
    replacement_events = []
    annual_rows = []
    stack_age_h = 0.0

    for year in range(1, case.project_life_y + 1):
        remaining_h = annual_operating_h
        year_h2 = 0.0
        year_elec_kwh = 0.0
        year_water_m3 = 0.0
        elapsed_operating_h_in_year = 0.0

        while remaining_h > 1e-12:
            life_left = case.stack_lifetime_h - stack_age_h
            seg_h = min(remaining_h, life_left)
            avg_age_h = stack_age_h + 0.5 * seg_h
            degraded_sec = case.system_sec_kwh_per_kg + incremental_sec_from_age(
                case.degradation_mv_per_kh, avg_age_h
            )

            if case.degradation_mode == "constant_production":
                h2_rate = h2_nameplate_kg_h
                electrolysis_kwh = h2_rate * degraded_sec * seg_h
            else:
                h2_rate = rated_electrolyzer_kw / degraded_sec
                electrolysis_kwh = rated_electrolyzer_kw * seg_h

            seg_h2 = h2_rate * seg_h
            downstream_kwh = seg_h2 * (comp_kwh_kg + pump_kwh_kg)
            year_h2 += seg_h2
            year_elec_kwh += electrolysis_kwh + downstream_kwh
            year_water_m3 += seg_h2 * water_m3_kg

            stack_age_h += seg_h
            remaining_h -= seg_h
            elapsed_operating_h_in_year += seg_h

            if stack_age_h >= case.stack_lifetime_h - 1e-9 and (
                year < case.project_life_y or remaining_h > 1e-12
            ):
                event_time = (year - 1) + elapsed_operating_h_in_year / annual_operating_h
                pv_cost += discount(stack_replacement_cost, case.discount_rate, event_time)
                replacement_events.append({
                    "year_fraction": event_time,
                    "cost_usd": stack_replacement_cost,
                })
                stack_age_h = 0.0

        fixed_om = installed_system_capex * case.fixed_om_fraction
        electricity_cost = year_elec_kwh * case.electricity_price_usd_kwh
        water_cost = year_water_m3 * case.water_price_usd_m3
        annual_cost = fixed_om + electricity_cost + water_cost
        pv_cost += discount(annual_cost, case.discount_rate, year)
        pv_h2 += discount(year_h2, case.discount_rate, year)
        annual_rows.append({
            "year": year,
            "h2_kg": year_h2,
            "electricity_kwh": year_elec_kwh,
            "electricity_cost_usd": electricity_cost,
            "water_m3": year_water_m3,
            "fixed_om_usd": fixed_om,
            "stack_age_end_h": stack_age_h,
        })

    return {
        "case": asdict(case),
        "rated_electrolyzer_kw": rated_electrolyzer_kw,
        "installed_system_capex_usd": installed_system_capex,
        "stack_replacement_cost_usd": stack_replacement_cost,
        "replacement_count": len(replacement_events),
        "replacement_events": replacement_events,
        "pv_cost_usd": pv_cost,
        "pv_h2_kg": pv_h2,
        "discounted_lifecycle_lcoh_usd_kg": pv_cost / pv_h2,
        "annual_rows": annual_rows,
        "compressor_specific_kwh_kg": comp_kwh_kg,
        "pump_specific_kwh_kg": pump_kwh_kg,
    }


def original_compressor_sanity() -> dict:
    b = DesignBasis()
    out = calculate(b)
    isothermal_min_kwh_kg = (
        b.h2_r_kj_kgk * b.compressor_inlet_k
        * math.log(b.h2_discharge_bar_abs / b.h2_suction_bar_abs)
        / 3600.0
    )
    return {
        "basis": f"{b.h2_suction_bar_abs:g}->{b.h2_discharge_bar_abs:g} bar, {b.compressor_stages} stages, idealized intercooling",
        "modeled_specific_kwh_kg": out["compressor_specific_kwh_kg"],
        "ideal_isothermal_lower_bound_kwh_kg": isothermal_min_kwh_kg,
        "modeled_to_isothermal_ratio": out["compressor_specific_kwh_kg"] / isothermal_min_kwh_kg,
        "interpretation": "screen must exceed same-basis ideal isothermal minimum; auxiliaries/leakage/vendor inefficiency are excluded",
    }


def dwsim_compressor_crosscheck() -> dict:
    dwsim_path = ROOT.parent / "09_dwsim-mcp" / "artifacts" / "green_h2_bop_compression_results.json"
    dwsim = json.loads(dwsim_path.read_text(encoding="utf-8"))
    target = next(x for x in dwsim["scenarios"] if x["hydrogen_kg_day"] == 3000)

    # Match the DWSIM validation basis: pure H2, 20 -> 200 bar, 308.15 K,
    # one adiabatic stage, 75% efficiency.
    matched_basis = replace(
        DesignBasis(),
        h2_suction_bar_abs=20.0,
        h2_discharge_bar_abs=200.0,
        compressor_stages=1,
        compressor_inlet_k=308.15,
        compressor_eta_isentropic=0.75,
        h2_k=float(target["ideal_screen"]["gamma_from_cp_T1"]),
    )
    ours = calculate(matched_basis)
    ours_kw = ours["compressor_shaft_power_kw"]
    dwsim_kw = float(target["dwsim_duty_kW"])
    return {
        "basis": "3000 kg/day H2, 20->200 bar, 308.15 K, one stage, eta_s=0.75",
        "mini_feed_constant_k_duty_kw": ours_kw,
        "dwsim_peng_robinson_duty_kw": dwsim_kw,
        "dwsim_nist_shomate_screen_kw": float(target["ideal_screen_duty_kW"]),
        "mini_feed_vs_dwsim_relative_diff": (ours_kw - dwsim_kw) / dwsim_kw,
        "dwsim_vs_nist_relative_diff": float(target["duty_relative_difference"]),
        "dwsim_physical_gates_pass": bool(target["all_physical_gates_pass"]),
    }


def doe_cases(electricity_price: float = 0.03, degradation_mode: str = "constant_production"):
    # DOE technical-target combinations. Electricity price, installation factor,
    # availability, water price and finance remain project scenario assumptions.
    return [
        LifecycleCase("DOE_2022_status", 55.0, 1000.0, 450.0, 40000.0, 4.8,
                      electricity_price_usd_kwh=electricity_price,
                      degradation_mode=degradation_mode),
        LifecycleCase("DOE_2026_target", 51.0, 250.0, 100.0, 80000.0, 2.3,
                      electricity_price_usd_kwh=electricity_price,
                      degradation_mode=degradation_mode),
        LifecycleCase("DOE_ultimate", 46.0, 150.0, 50.0, 80000.0, 2.0,
                      electricity_price_usd_kwh=electricity_price,
                      degradation_mode=degradation_mode),
    ]


def lhs(n: int, bounds: dict[str, tuple[float, float]], seed: int = 20260830):
    rng = random.Random(seed)
    keys = list(bounds)
    columns = {}
    for key in keys:
        lo, hi = bounds[key]
        vals = [lo + (hi - lo) * ((i + rng.random()) / n) for i in range(n)]
        rng.shuffle(vals)
        columns[key] = vals
    for i in range(n):
        yield {k: columns[k][i] for k in keys}


def target_component_decomposition(electricity_price: float = 0.03) -> dict:
    base = LifecycleCase(
        "target_no_replacement_no_degradation", 51.0, 250.0, 0.0, 1e12, 0.0,
        electricity_price_usd_kwh=electricity_price,
    )
    replacement_only = LifecycleCase(
        "target_replacement_only", 51.0, 250.0, 100.0, 80000.0, 0.0,
        electricity_price_usd_kwh=electricity_price,
    )
    full = LifecycleCase(
        "target_replacement_plus_degradation", 51.0, 250.0, 100.0, 80000.0, 2.3,
        electricity_price_usd_kwh=electricity_price,
    )
    a = lifecycle_lcoh(base)
    b = lifecycle_lcoh(replacement_only)
    c = lifecycle_lcoh(full)
    return {
        "electricity_price_usd_kwh": electricity_price,
        "baseline_lcoh_usd_kg": a["discounted_lifecycle_lcoh_usd_kg"],
        "replacement_only_lcoh_usd_kg": b["discounted_lifecycle_lcoh_usd_kg"],
        "replacement_plus_degradation_lcoh_usd_kg": c["discounted_lifecycle_lcoh_usd_kg"],
        "replacement_adder_usd_kg": b["discounted_lifecycle_lcoh_usd_kg"] - a["discounted_lifecycle_lcoh_usd_kg"],
        "degradation_adder_usd_kg": c["discounted_lifecycle_lcoh_usd_kg"] - b["discounted_lifecycle_lcoh_usd_kg"],
        "combined_adder_usd_kg": c["discounted_lifecycle_lcoh_usd_kg"] - a["discounted_lifecycle_lcoh_usd_kg"],
        "replacement_count": c["replacement_count"],
    }


def one_at_a_time_sensitivity() -> list[dict]:
    base = LifecycleCase(
        "DOE_2026_target_OAT", 51.0, 250.0, 100.0, 80000.0, 2.3,
        electricity_price_usd_kwh=0.03,
        availability=0.90,
        installation_factor=1.80,
    )
    baseline = lifecycle_lcoh(base)["discounted_lifecycle_lcoh_usd_kg"]
    ranges = {
        "electricity_price_usd_kwh": (0.02, 0.08),
        "system_sec_kwh_per_kg": (46.0, 55.0),
        "system_capex_usd_kw": (150.0, 1000.0),
        "stack_capex_usd_kw": (50.0, 450.0),
        "stack_lifetime_h": (40000.0, 80000.0),
        "degradation_mv_per_kh": (2.0, 4.8),
        "availability": (0.60, 0.95),
        "installation_factor": (1.50, 2.00),
    }
    rows = []
    for parameter, (lo, hi) in ranges.items():
        low_case = replace(base, **{parameter: lo})
        high_case = replace(base, **{parameter: hi})
        low = lifecycle_lcoh(low_case)["discounted_lifecycle_lcoh_usd_kg"]
        high = lifecycle_lcoh(high_case)["discounted_lifecycle_lcoh_usd_kg"]
        rows.append({
            "parameter": parameter,
            "baseline_lcoh_usd_kg": baseline,
            "low_value": lo,
            "low_lcoh_usd_kg": low,
            "high_value": hi,
            "high_lcoh_usd_kg": high,
            "low_delta_usd_kg": low - baseline,
            "high_delta_usd_kg": high - baseline,
            "span_usd_kg": abs(high - low),
        })
    return sorted(rows, key=lambda r: r["span_usd_kg"], reverse=True)


def bounded_sensitivity(n: int = 2000):
    # These are bounded scenario ranges, not probability distributions.
    bounds = {
        "electricity_price_usd_kwh": (0.02, 0.08),  # project scenario
        "system_sec_kwh_per_kg": (46.0, 55.0),      # DOE ultimate -> 2022 status
        "system_capex_usd_kw": (150.0, 1000.0),     # DOE ultimate -> 2022 status
        "stack_capex_usd_kw": (50.0, 450.0),        # DOE ultimate -> 2022 status
        "stack_lifetime_h": (40000.0, 80000.0),     # DOE 2022 status -> 2026 target
        "degradation_mv_per_kh": (2.0, 4.8),        # DOE ultimate -> 2022 status
        "availability": (0.60, 0.95),               # project scenario
        "installation_factor": (1.50, 2.00),        # project scenario
    }
    rows = []
    for i, x in enumerate(lhs(n, bounds)):
        c = LifecycleCase(
            name=f"LHS_{i:04d}",
            system_sec_kwh_per_kg=x["system_sec_kwh_per_kg"],
            system_capex_usd_kw=x["system_capex_usd_kw"],
            stack_capex_usd_kw=x["stack_capex_usd_kw"],
            stack_lifetime_h=x["stack_lifetime_h"],
            degradation_mv_per_kh=x["degradation_mv_per_kh"],
            electricity_price_usd_kwh=x["electricity_price_usd_kwh"],
            availability=x["availability"],
            installation_factor=x["installation_factor"],
        )
        out = lifecycle_lcoh(c)
        rows.append({**x, "lcoh_usd_kg": out["discounted_lifecycle_lcoh_usd_kg"],
                     "replacement_count": out["replacement_count"]})
    return bounds, rows


def rank_correlations(rows):
    # Spearman ranks implemented without external dependencies.
    keys = [k for k in rows[0] if k not in {"lcoh_usd_kg", "replacement_count"}]
    y = [r["lcoh_usd_kg"] for r in rows]

    def ranks(vals):
        order = sorted(range(len(vals)), key=lambda i: vals[i])
        out = [0.0] * len(vals)
        for rank, idx in enumerate(order, start=1):
            out[idx] = float(rank)
        return out

    ry = ranks(y)
    my = sum(ry) / len(ry)
    sy = math.sqrt(sum((z - my) ** 2 for z in ry))
    ans = []
    for key in keys:
        rx = ranks([r[key] for r in rows])
        mx = sum(rx) / len(rx)
        sx = math.sqrt(sum((z - mx) ** 2 for z in rx))
        rho = sum((a-mx)*(b-my) for a,b in zip(rx,ry)) / (sx*sy)
        ans.append({"parameter": key, "spearman_rho": rho, "abs_rho": abs(rho)})
    return sorted(ans, key=lambda x: x["abs_rho"], reverse=True)


def quantile(vals, q):
    s = sorted(vals)
    pos = (len(s)-1) * q
    lo = int(math.floor(pos)); hi = int(math.ceil(pos))
    if lo == hi:
        return s[lo]
    return s[lo] * (hi-pos) + s[hi] * (pos-lo)


def run():
    ART = ROOT / "artifacts"
    DOC = ROOT / "docs"
    ART.mkdir(exist_ok=True)

    original = calculate(DesignBasis())
    no_degradation = LifecycleCase(
        "original_basis_no_degradation",
        51.0, 250.0, 0.0, 1e12, 0.0,
        electricity_price_usd_kwh=0.03,
    )
    pv_equivalent = lifecycle_lcoh(no_degradation)
    closure = {
        "original_annualized_lcoh_usd_kg": original["screening_lcoh_usd_kg"],
        "discounted_pv_lcoh_usd_kg": pv_equivalent["discounted_lifecycle_lcoh_usd_kg"],
        "relative_difference": (
            pv_equivalent["discounted_lifecycle_lcoh_usd_kg"] - original["screening_lcoh_usd_kg"]
        ) / original["screening_lcoh_usd_kg"],
    }

    doe_rows = []
    for price in (0.03, 0.05, 0.07):
        for mode in ("constant_production", "fixed_power"):
            for c in doe_cases(price, mode):
                o = lifecycle_lcoh(c)
                doe_rows.append({
                    "case": c.name,
                    "electricity_price_usd_kwh": price,
                    "degradation_mode": mode,
                    "system_sec_kwh_per_kg": c.system_sec_kwh_per_kg,
                    "system_capex_usd_kw": c.system_capex_usd_kw,
                    "stack_capex_usd_kw": c.stack_capex_usd_kw,
                    "stack_lifetime_h": c.stack_lifetime_h,
                    "degradation_mv_per_kh": c.degradation_mv_per_kh,
                    "replacement_count": o["replacement_count"],
                    "discounted_lifecycle_lcoh_usd_kg": o["discounted_lifecycle_lcoh_usd_kg"],
                })

    oat_rows = one_at_a_time_sensitivity()
    bounds, samples = bounded_sensitivity(2000)
    vals = [r["lcoh_usd_kg"] for r in samples]
    sensitivity_summary = {
        "classification": "deterministic seeded Latin-hypercube exploration of bounded scenarios; not a calibrated probability distribution",
        "seed": 20260830,
        "samples": len(samples),
        "bounds": bounds,
        "lcoh_min": min(vals),
        "lcoh_p05": quantile(vals, 0.05),
        "lcoh_median": quantile(vals, 0.50),
        "lcoh_p95": quantile(vals, 0.95),
        "lcoh_max": max(vals),
        "rank_correlations": rank_correlations(samples),
    }

    comp_sanity = original_compressor_sanity()
    cross = dwsim_compressor_crosscheck()
    decomposition = target_component_decomposition(0.03)
    result = {
        "method_closure": closure,
        "target_component_decomposition": decomposition,
        "original_compressor_sanity": comp_sanity,
        "dwsim_cross_validation": cross,
        "doe_scenario_rows": doe_rows,
        "one_at_a_time_sensitivity": oat_rows,
        "bounded_sensitivity_summary": sensitivity_summary,
    }
    (ART / "publication_upgrade_summary.json").write_text(json.dumps(result, indent=2), encoding="utf-8")

    with (ART / "publication_doe_lifecycle_scenarios.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(doe_rows[0]))
        w.writeheader(); w.writerows(doe_rows)

    with (ART / "publication_oat_sensitivity.csv").open("w", newline="", encoding="utf-8") as f:
        fields = list(oat_rows[0])
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader(); w.writerows(oat_rows)

    with (ART / "publication_lhs_sensitivity.csv").open("w", newline="", encoding="utf-8") as f:
        fields = list(samples[0])
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader(); w.writerows(samples)

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    run()
