# Technical Memo — Green Hydrogen Balance-of-Plant Mini-FEED

## 1. Purpose
This independent portfolio case develops a preliminary balance-of-plant package for a 3,000 kg/day PEM hydrogen facility. The purpose is to demonstrate traceable process calculations, equipment screening, controls/safeguards thinking, and mini-FEED deliverables without implying vendor, employer, or detailed-design authority.

## 2. Basis and provenance
- Nameplate hydrogen: 3,000 kg/day = 125 kg/h.
- DOE 2026 PEM **system** energy target: 51 kWh/kg H2, used only as a public benchmark.
- DOE 2026 uninstalled PEM **system** capital-cost target: USD 250/kW, used only as a benchmark scenario.
- DOE notes the low-cost hydrogen target cases assume electricity around or below USD 0.03/kWh with high availability; USD 0.03/kWh is therefore the benchmark power-price case.
- Portfolio assumptions: 90% availability, +15% water makeup, 31→351 bar(abs) three-stage compression, 75% isentropic efficiency, 40 m water-pump head, 70% pump efficiency, separator superficial-velocity limit 0.10 m/s, 1.8 installation factor, 2% fixed O&M, USD 2/m3 water, 8% discount rate and 20-year project life.

DOE values are guideposts, not vendor guarantees. Portfolio assumptions are deliberately labeled and sensitivity-tested.

## 3. Method
A Python 3.13.5 standard-library model calculates:
1. electrolysis material balance and annual production;
2. electrical input, H2 LHV energy rate and screening heat rejection;
3. cooling-water circulation and heat-exchanger area;
4. ideal-gas three-stage H2 compression with equal pressure ratios and idealized intercooling;
5. DI-water pump design flow and hydraulic/shaft power;
6. H2 separator gas flow and preliminary gas-disengagement diameter;
7. annualized screening economics and an electricity-price/CAPEX sensitivity grid.

Reproducible generators create CSV evidence, a one-page summary SVG and a P&ID-level SVG. The test suite validates calculation invariants, invalid inputs, sensitivity direction, CSV contents and SVG parseability.

## 4. Validated base-case results
| Item | Result |
|---|---:|
| Hydrogen product | 125.000 kg/h |
| Oxygen byproduct | 1,000.000 kg/h |
| Design makeup water | 1,293.750 kg/h |
| Electrolyzer-system power | 6.375 MW |
| Preliminary heat rejection | 2.209 MW |
| Cooling-water screen, 10 C rise | 52.841 kg/s |
| Preliminary HX area | 184.063 m2 |
| Compressor shaft power | 163.232 kW |
| Compression specific energy | 1.3059 kWh/kg H2 |
| DI-water pump design flow | 1.5525 m3/h |
| DI-water pump shaft power | 0.2417 kW |
| H2 separator gas flow at 31 bar(abs), 313.15 K | 52.080 m3/h |
| H2 separator screening diameter | 0.515 m |
| Annual H2 at 90% availability | 985,500 kg/y |
| DOE-target uninstalled electrolyzer-system CAPEX screen | USD 1.594M |
| Installed electrolyzer-system CAPEX screen, 1.8 factor | USD 2.869M |
| Screening LCOH, USD 0.03/kWh + USD 250/kW system CAPEX | USD 1.945/kg H2 |

## 5. Economic sensitivity
The transparent 3×3 grid spans electricity prices of USD 0.03/0.05/0.07 per kWh and uninstalled electrolyzer-system CAPEX of USD 250/500/1,000 per kW.

- Lowest modeled case: **USD 1.9446/kg** at USD 0.03/kWh and USD 250/kW.
- Same electricity with USD 1,000/kW system CAPEX: **USD 3.0088/kg**.
- USD 0.05/kWh with USD 250/kW system CAPEX: **USD 2.9908/kg**.
- Highest modeled case: **USD 5.1011/kg** at USD 0.07/kWh and USD 1,000/kW.

This screening demonstrates strong electricity-price sensitivity. It is not a bankable LCOH estimate.

## 6. Engineering deliverables
- Engineering basis and source/provenance register.
- Reproducible mass/energy, equipment-screening and TEA code.
- Preliminary PFD.
- P&ID-level H2 separation/compression narrative and vector schematic.
- Preliminary equipment list and equipment datasheets.
- Control philosophy.
- Preliminary HAZOP/safeguards table.
- Commissioning/PSSR checklist.
- One-page recruiter-readable SVG summary.
- CSV summary and TEA sensitivity evidence.

## 7. Validation
The final validation runner executed **14 tests with 0 failures and 0 errors**. Tests cover:
- nameplate production conversion;
- H2/O2/water stoichiometry;
- energy-direction sanity;
- compressor pressure-ratio closure;
- pump and separator positive sizing;
- capital-recovery factor;
- positive screening LCOH;
- invalid-availability rejection;
- deliberately nonphysical SEC behavior;
- required metric presence in the generated CSV;
- sensitivity-grid size and expected monotonic directions;
- parseability of both SVG deliverables.

## 8. Limitations
This is a portfolio screening mini-FEED, not detailed engineering. It excludes vendor stack curves, electrolyzer turndown/degradation modeling, water-treatment reject modeling, rigorous hydrogen real-gas compression, compressor CAPEX, storage/dryer vendor costs, pressure-vessel mechanical design, relief-device sizing, hazardous-area classification, SIL allocation, detailed EPC estimate, taxes, project-specific financing, permitting, and formal code compliance.

## 9. Recommendation
For portfolio use, the package is sufficient to support claims of preliminary process design, engineering calculations, equipment screening, process documentation, HAZOP/PSSR awareness and transparent TEA sensitivity. For an actual project, the next step would be vendor-data reconciliation and formal multidisciplinary design review rather than further refinement of the unsourced screening assumptions.
