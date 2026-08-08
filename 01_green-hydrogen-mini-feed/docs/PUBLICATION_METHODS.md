# Publication Upgrade Methods

## 1. Baseline process model
The original mini-FEED model fixes hydrogen output at 3,000 kg/day (125 kg/h), uses electrolysis stoichiometry for water and oxygen, and screens cooling, heat exchange, hydrogen separation, water pumping and mechanical compression.

The original baseline used the DOE 2026 **system** SEC target of 51 kWh/kg H2 and DOE 2026 system uninstalled CAPEX target of USD 250/kW as benchmark inputs.

## 2. Discounted lifecycle cost model
The publication upgrade calculates:

LCOH = PV(all modeled lifecycle costs) / PV(hydrogen production)

Initial modeled cost:
- installed electrolyzer-system CAPEX = rated system kW × DOE scenario system CAPEX × project installation factor.

Annual modeled costs:
- electrolysis electricity;
- downstream compression and water-pump electricity;
- fixed O&M as a fraction of installed system CAPEX;
- makeup water.

Replacement:
- when cumulative stack operating hours reach the selected lifetime, a replacement screen equal to rated kW × DOE scenario stack CAPEX is added at the replacement time and discounted to year zero.

This remains simpler than DOE H2A. Taxes, debt/equity structure, depreciation, incentives, construction schedule and detailed working capital are excluded.

## 3. Degradation conversion
DOE degradation is supplied as mV per 1,000 operating hours. Incremental ideal cell electricity is approximated from Faraday's law:

ΔSEC = ΔV × 2F / (3.6e6 × M_H2)

which gives 26.590354 kWh/kg H2 per cell volt.

Two bounding operational interpretations are evaluated:
- **constant production**: hydrogen rate is held fixed and additional electricity is allowed as voltage rises;
- **fixed power**: electrolyzer electrical input stays at initial rated power and hydrogen production declines as effective SEC rises.

Neither boundary models dispatch constraints, cell-by-cell heterogeneity or a vendor end-of-life controller.

## 4. Compressor validation
The original design screen uses a three-stage 31→351 bar ideal-gas relation with idealized intercooling.

For validation of the underlying compressor equation only, the code is re-run on the exact sibling DWSIM validation basis:
- 3,000 kg H2/day;
- 20→200 bar;
- 308.15 K inlet;
- one adiabatic stage;
- 75% isentropic efficiency.

Results are compared against:
- DWSIM 10.2.3 Peng–Robinson;
- an independent NIST-Shomate ideal-gas screen already preserved in the DWSIM project.

This validates the equation on the matched basis. It does **not** validate the original 31→351 bar three-stage equipment selection.

## 5. DOE scenario matrix
Three technology combinations are evaluated:
- DOE 2022 status;
- DOE 2026 target;
- DOE ultimate target.

Each is evaluated at 0.03, 0.05 and 0.07 USD/kWh under both degradation modes.

DOE values remain public guideposts, not plant/vendor performance claims.

## 6. Bounded scenario-space exploration
A deterministic 2,000-point Latin-hypercube design uses seed 20260830.

Source-anchored ranges:
- system SEC: 46–55 kWh/kg;
- system CAPEX: 150–1,000 USD/kW;
- stack CAPEX: 50–450 USD/kW;
- stack lifetime: 40,000–80,000 h;
- degradation: 2.0–4.8 mV/kh.

Project scenario ranges:
- electricity price: 0.02–0.08 USD/kWh;
- availability: 0.60–0.95;
- installation factor: 1.50–2.00.

The resulting 5th/50th/95th percentiles describe the sampled bounded design space only. They are not probabilistic uncertainty/confidence intervals.

Spearman rank correlation is used solely as a global monotonic sensitivity screen.

## 7. Reproducibility
Core publication-upgrade script:
- `src/publication_upgrade.py`

Machine-readable outputs:
- `artifacts/publication_upgrade_summary.json`
- `artifacts/publication_doe_lifecycle_scenarios.csv`
- `artifacts/publication_lhs_sensitivity.csv`

The original evidence package is preserved separately so the publication upgrade does not rewrite historical validated results.


## 8. Exact-basis real-fluid compressor validation
A separate optional validation environment is pinned through `requirements-publication-validation.txt`:
- CoolProp 8.0.0;
- NumPy 2.5.2 as the package dependency installed by pip.

The core model does not import CoolProp.

For each of the three equal-ratio stages on the original 31→351 bar basis:
1. obtain inlet enthalpy and entropy from CoolProp at 313.15 K and stage inlet pressure;
2. solve the isentropic outlet enthalpy at the next stage pressure and constant inlet entropy;
3. calculate actual enthalpy rise as `(h2s-h1)/eta_s` with eta_s=0.75;
4. obtain the actual discharge temperature from outlet pressure and enthalpy;
5. intercool back to 313.15 K at the new pressure before the next compressor stage;
6. sum stage work and convert J/kg to kWh/kg.

The predeclared agreement gate for the simplified constant-k screen is an absolute difference below 10% versus the CoolProp real-fluid result on the exact same staging basis.

Observed:
- constant-k screen: 1.305856 kWh/kg H2;
- CoolProp real-fluid: 1.398619 kWh/kg H2;
- relative difference: +7.1036%;
- CoolProp isentropic work before the 75% efficiency correction: 1.048964 kWh/kg H2;
- calculated shaft power at 125 kg/h: 174.827 kW real-fluid versus 163.232 kW simple screen;
- stage discharge temperatures: 422.25, 422.88 and 424.18 K;
- compressibility factor rises from about 1.018 at the first-stage inlet to about 1.161 at the final discharge.

All modeled states are above hydrogen's 33.14 K critical temperature and CoolProp labels them supercritical. No liquid/two-phase state occurs.

A first validation test incorrectly required the literal phase label `gas` and failed. The test was corrected because the assumption—not the real-fluid result—was physically wrong. The numeric 10% agreement gate was not changed after seeing the result.

## 9. System-energy boundary correction
The original quantity
`system electrical input - H2 LHV energy`
is retained only as a **system-level non-H2 energy upper-bound screen**.

It is not a validated electrolyzer cooling duty because the DOE system SEC benchmark is a system-level quantity and the target table does not specify a delivered hydrogen pressure boundary that allows the project to infer precisely which downstream loads are embedded.

Consequences:
- the 2.209 MW difference is not used as a manuscript headline cooling duty;
- the 184.063 m2 heat-exchanger area is supplemental/illustrative only;
- downstream 31→351 bar compression remains separately identified in the lifecycle accounting;
- no claim is made that DOE's 51 kWh/kg target includes or excludes that delivery-compression step.

## 10. Verification environments
Two independent reproduction paths are retained:
1. **Core clean environment** — fresh Python venv, no third-party packages, 27/27 project tests passed.
2. **Publication thermodynamic-validation environment** — pinned CoolProp 8.0.0 environment, 6/6 real-fluid compressor tests passed.

This separation prevents the validation dependency from becoming an undeclared requirement of the original model.
