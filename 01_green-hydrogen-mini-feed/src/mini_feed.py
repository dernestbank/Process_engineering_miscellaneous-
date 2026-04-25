from dataclasses import dataclass
import math

@dataclass(frozen=True)
class DesignBasis:
    h2_kg_per_day: float = 3000.0
    system_sec_kwh_per_kg: float = 51.0
    availability: float = 0.90
    water_stoich_kg_per_kg_h2: float = 9.0
    water_makeup_factor: float = 1.15
    h2_lhv_kwh_per_kg: float = 33.33
    cooling_delta_t_c: float = 10.0
    cp_water_kj_kgk: float = 4.18
    hx_u_w_m2k: float = 800.0
    hx_lmtd_k: float = 15.0
    h2_suction_bar_abs: float = 31.0
    h2_discharge_bar_abs: float = 351.0
    compressor_stages: int = 3
    compressor_eta_isentropic: float = 0.75
    compressor_inlet_k: float = 313.15
    h2_k: float = 1.40
    h2_r_kj_kgk: float = 4.124
    water_density_kg_m3: float = 1000.0
    water_pump_design_factor: float = 1.20
    water_pump_head_m: float = 40.0
    water_pump_efficiency: float = 0.70
    gravity_m_s2: float = 9.80665
    separator_gas_temp_k: float = 313.15
    separator_pressure_bar_abs: float = 31.0
    h2_mw_kg_per_kmol: float = 2.01588
    ideal_gas_r_kpa_m3_kmol_k: float = 8.314462618
    separator_max_superficial_velocity_m_s: float = 0.10
    separator_diameter_design_factor: float = 1.20
    electricity_price_usd_kwh: float = 0.03
    electrolyzer_system_capex_usd_kw: float = 250.0
    installation_factor: float = 1.80
    fixed_om_fraction_installed_capex: float = 0.02
    water_price_usd_m3: float = 2.00
    discount_rate: float = 0.08
    project_life_years: int = 20

def capital_recovery_factor(rate: float, years: int) -> float:
    if years <= 0:
        raise ValueError("years must be positive")
    if rate == 0:
        return 1.0 / years
    return rate * (1 + rate) ** years / ((1 + rate) ** years - 1)

def calculate(b=DesignBasis()):
    if b.h2_kg_per_day <= 0:
        raise ValueError("hydrogen production must be positive")
    if not 0 < b.availability <= 1:
        raise ValueError("availability must be in (0, 1]")
    if b.system_sec_kwh_per_kg <= 0:
        raise ValueError("SEC must be positive")
    if b.compressor_stages <= 0:
        raise ValueError("compressor stages must be positive")

    h2_h = b.h2_kg_per_day / 24.0
    o2_h = 8.0 * h2_h
    water_stoich_h = b.water_stoich_kg_per_kg_h2 * h2_h
    water_makeup_h = water_stoich_h * b.water_makeup_factor
    electrical_kw = h2_h * b.system_sec_kwh_per_kg
    h2_energy_kw = h2_h * b.h2_lhv_kwh_per_kg
    heat_rejection_kw = electrical_kw - h2_energy_kw
    cooling_kg_s = heat_rejection_kw / (b.cp_water_kj_kgk * b.cooling_delta_t_c)
    hx_area_m2 = heat_rejection_kw * 1000.0 / (b.hx_u_w_m2k * b.hx_lmtd_k)
    annual_operating_h = 8760.0 * b.availability
    annual_h2_kg = h2_h * annual_operating_h

    stage_ratio = (b.h2_discharge_bar_abs / b.h2_suction_bar_abs) ** (1.0 / b.compressor_stages)
    exponent = (b.h2_k - 1.0) / b.h2_k
    stage_work_kj_kg = (
        b.h2_k / (b.h2_k - 1.0)
        * b.h2_r_kj_kgk
        * b.compressor_inlet_k
        * (stage_ratio ** exponent - 1.0)
        / b.compressor_eta_isentropic
    )
    comp_specific_kwh_kg = stage_work_kj_kg * b.compressor_stages / 3600.0
    compressor_kw = comp_specific_kwh_kg * h2_h

    pump_design_mass_kg_h = water_makeup_h * b.water_pump_design_factor
    pump_design_flow_m3_h = pump_design_mass_kg_h / b.water_density_kg_m3
    pump_flow_m3_s = pump_design_flow_m3_h / 3600.0
    pump_hydraulic_kw = (
        b.water_density_kg_m3
        * b.gravity_m_s2
        * pump_flow_m3_s
        * b.water_pump_head_m
        / 1000.0
    )
    pump_shaft_kw = pump_hydraulic_kw / b.water_pump_efficiency

    h2_kmol_h = h2_h / b.h2_mw_kg_per_kmol
    separator_pressure_kpa = b.separator_pressure_bar_abs * 100.0
    separator_gas_m3_h = (
        h2_kmol_h
        * b.ideal_gas_r_kpa_m3_kmol_k
        * b.separator_gas_temp_k
        / separator_pressure_kpa
    )
    separator_area_m2 = (
        separator_gas_m3_h / 3600.0
    ) / b.separator_max_superficial_velocity_m_s
    separator_diameter_m = (
        math.sqrt(4.0 * separator_area_m2 / math.pi)
        * b.separator_diameter_design_factor
    )

    uninstalled_capex_usd = electrical_kw * b.electrolyzer_system_capex_usd_kw
    installed_capex_usd = uninstalled_capex_usd * b.installation_factor
    crf = capital_recovery_factor(b.discount_rate, b.project_life_years)
    annualized_capex_usd = installed_capex_usd * crf
    annual_fixed_om_usd = (
        installed_capex_usd * b.fixed_om_fraction_installed_capex
    )
    annual_electricity_kwh = (
        electrical_kw + compressor_kw + pump_shaft_kw
    ) * annual_operating_h
    annual_electricity_cost_usd = (
        annual_electricity_kwh * b.electricity_price_usd_kwh
    )
    annual_water_m3 = (
        water_makeup_h / b.water_density_kg_m3 * annual_operating_h
    )
    annual_water_cost_usd = annual_water_m3 * b.water_price_usd_m3
    annual_screening_cost_usd = (
        annualized_capex_usd
        + annual_fixed_om_usd
        + annual_electricity_cost_usd
        + annual_water_cost_usd
    )
    screening_lcoh_usd_kg = annual_screening_cost_usd / annual_h2_kg

    return {
        "h2_kg_h": h2_h,
        "o2_byproduct_kg_h": o2_h,
        "stoich_water_kg_h": water_stoich_h,
        "design_makeup_water_kg_h": water_makeup_h,
        "electrolyzer_system_power_kw": electrical_kw,
        "h2_lhv_power_kw": h2_energy_kw,
        "preliminary_heat_rejection_kw": heat_rejection_kw,
        "cooling_water_kg_s_at_10C_rise": cooling_kg_s,
        "preliminary_hx_area_m2": hx_area_m2,
        "annual_operating_hours": annual_operating_h,
        "annual_h2_kg_at_availability": annual_h2_kg,
        "compressor_stage_pressure_ratio": stage_ratio,
        "compressor_specific_kwh_kg": comp_specific_kwh_kg,
        "compressor_shaft_power_kw": compressor_kw,
        "water_pump_design_flow_m3_h": pump_design_flow_m3_h,
        "water_pump_hydraulic_power_kw": pump_hydraulic_kw,
        "water_pump_shaft_power_kw": pump_shaft_kw,
        "separator_h2_gas_flow_m3_h": separator_gas_m3_h,
        "separator_required_gas_area_m2": separator_area_m2,
        "separator_screening_diameter_m": separator_diameter_m,
        "uninstalled_electrolyzer_system_capex_usd": uninstalled_capex_usd,
        "installed_electrolyzer_system_capex_screen_usd": installed_capex_usd,
        "capital_recovery_factor": crf,
        "annualized_capex_usd_y": annualized_capex_usd,
        "annual_fixed_om_usd_y": annual_fixed_om_usd,
        "annual_electricity_kwh_y": annual_electricity_kwh,
        "annual_electricity_cost_usd_y": annual_electricity_cost_usd,
        "annual_water_m3_y": annual_water_m3,
        "annual_water_cost_usd_y": annual_water_cost_usd,
        "screening_lcoh_usd_kg": screening_lcoh_usd_kg,
    }

if __name__ == "__main__":
    for key, value in calculate().items():
        print(f"{key}={value:.6f}")
