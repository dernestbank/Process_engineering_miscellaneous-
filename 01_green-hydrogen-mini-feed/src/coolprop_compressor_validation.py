from __future__ import annotations

from pathlib import Path
import json
import math
import sys

from CoolProp import CoolProp
from CoolProp.CoolProp import PropsSI, PhaseSI

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from mini_feed import DesignBasis, calculate

FLUID = "Hydrogen"


def validate_actual_basis() -> dict:
    b = DesignBasis()
    pressure_ratio_stage = (b.h2_discharge_bar_abs / b.h2_suction_bar_abs) ** (1.0 / b.compressor_stages)
    t_intercool_k = b.compressor_inlet_k
    eta = b.compressor_eta_isentropic

    stages = []
    total_actual_j_kg = 0.0
    total_isentropic_j_kg = 0.0
    p1_pa = b.h2_suction_bar_abs * 1e5

    for stage in range(1, b.compressor_stages + 1):
        p2_pa = p1_pa * pressure_ratio_stage
        t1 = t_intercool_k

        h1 = PropsSI("H", "T", t1, "P", p1_pa, FLUID)
        s1 = PropsSI("S", "T", t1, "P", p1_pa, FLUID)
        z1 = PropsSI("Z", "T", t1, "P", p1_pa, FLUID)
        rho1 = PropsSI("D", "T", t1, "P", p1_pa, FLUID)
        phase1 = PhaseSI("T", t1, "P", p1_pa, FLUID)

        h2s = PropsSI("H", "P", p2_pa, "S", s1, FLUID)
        t2s = PropsSI("T", "P", p2_pa, "H", h2s, FLUID)
        isentropic_dh = h2s - h1
        actual_dh = isentropic_dh / eta
        h2 = h1 + actual_dh
        t2 = PropsSI("T", "P", p2_pa, "H", h2, FLUID)
        s2 = PropsSI("S", "P", p2_pa, "H", h2, FLUID)
        z2 = PropsSI("Z", "P", p2_pa, "H", h2, FLUID)
        rho2 = PropsSI("D", "P", p2_pa, "H", h2, FLUID)
        phase2 = PhaseSI("P", p2_pa, "H", h2, FLUID)

        # Intercooler target back to the stated compressor inlet temperature.
        h_intercooled = PropsSI("H", "T", t_intercool_k, "P", p2_pa, FLUID)
        intercooler_duty_j_kg = h2 - h_intercooled

        stages.append({
            "stage": stage,
            "inlet_pressure_bar": p1_pa / 1e5,
            "outlet_pressure_bar": p2_pa / 1e5,
            "pressure_ratio": p2_pa / p1_pa,
            "inlet_temperature_K": t1,
            "isentropic_outlet_temperature_K": t2s,
            "actual_outlet_temperature_K": t2,
            "inlet_phase": phase1,
            "outlet_phase": phase2,
            "inlet_Z": z1,
            "outlet_Z": z2,
            "inlet_density_kg_m3": rho1,
            "outlet_density_kg_m3": rho2,
            "isentropic_work_kJ_kg": isentropic_dh / 1000.0,
            "actual_work_kJ_kg": actual_dh / 1000.0,
            "intercooler_duty_kJ_kg": intercooler_duty_j_kg / 1000.0,
            "entropy_generation_proxy_J_kgK": s2 - s1,
        })
        total_actual_j_kg += actual_dh
        total_isentropic_j_kg += isentropic_dh
        p1_pa = p2_pa

    coolprop_specific_kwh_kg = total_actual_j_kg / 3.6e6
    coolprop_isentropic_kwh_kg = total_isentropic_j_kg / 3.6e6
    mini = calculate(b)
    mini_specific_kwh_kg = mini["compressor_specific_kwh_kg"]

    mass_flow_kg_s = mini["h2_kg_h"] / 3600.0
    coolprop_power_kw = coolprop_specific_kwh_kg * mini["h2_kg_h"]
    mini_power_kw = mini["compressor_shaft_power_kw"]

    tcrit_k = PropsSI("Tcrit", FLUID)
    result = {
        "tool": {
            "CoolProp_version": CoolProp.get_global_param_string("version"),
            "CoolProp_gitrevision": CoolProp.get_global_param_string("gitrevision"),
            "fluid": FLUID,
            "critical_temperature_K": tcrit_k,
        },
        "basis": {
            "h2_kg_day": b.h2_kg_per_day,
            "h2_kg_h": mini["h2_kg_h"],
            "suction_bar_abs": b.h2_suction_bar_abs,
            "discharge_bar_abs": b.h2_discharge_bar_abs,
            "stages": b.compressor_stages,
            "equal_stage_ratio": pressure_ratio_stage,
            "intercool_temperature_K": t_intercool_k,
            "isentropic_efficiency": eta,
        },
        "stages": stages,
        "summary": {
            "mini_feed_constant_k_specific_kwh_kg": mini_specific_kwh_kg,
            "coolprop_realfluid_specific_kwh_kg": coolprop_specific_kwh_kg,
            "coolprop_isentropic_specific_kwh_kg_before_efficiency": coolprop_isentropic_kwh_kg,
            "relative_difference_coolprop_vs_minifeed": (
                coolprop_specific_kwh_kg - mini_specific_kwh_kg
            ) / mini_specific_kwh_kg,
            "mini_feed_power_kw": mini_power_kw,
            "coolprop_realfluid_power_kw": coolprop_power_kw,
            "mass_flow_kg_s": mass_flow_kg_s,
            "all_states_above_critical_temperature": all(
                s["inlet_temperature_K"] > tcrit_k and s["actual_outlet_temperature_K"] > tcrit_k
                for s in stages
            ),
            "no_liquid_or_two_phase_states": all(
                all(tag not in str(s[key]).lower() for tag in ("liquid", "twophase", "two_phase"))
                for s in stages for key in ("inlet_phase", "outlet_phase")
            ),
            "all_stage_work_positive": all(s["actual_work_kJ_kg"] > 0 for s in stages),
            "all_intercooler_duty_positive": all(s["intercooler_duty_kJ_kg"] > 0 for s in stages),
            "final_pressure_bar": stages[-1]["outlet_pressure_bar"],
            "pressure_target_error_bar": stages[-1]["outlet_pressure_bar"] - b.h2_discharge_bar_abs,
        },
    }
    return result


if __name__ == "__main__":
    out = validate_actual_basis()
    artifact = ROOT / "artifacts" / "coolprop_actual_basis_compressor_validation.json"
    artifact.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))
