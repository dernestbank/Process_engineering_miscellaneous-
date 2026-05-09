# DRAFT — NOT YET PREPRINT-READY

# A Reproducible Screening Mini-FEED Framework for PEM Green Hydrogen: Balance-of-Plant Validation, Degradation-Aware Lifecycle Costing, and Bounded Scenario Sensitivity

**Document status:** Internal publication-quality draft, 2026-08-30  
**Publication Quality Gate:** NOT YET PASSED  
**Project boundary:** Independent portfolio engineering case study. No vendor design, EPC authority, construction issue, code certification, bankable feasibility, or operating-plant claim.

## Abstract
Early-stage green-hydrogen studies often combine public electrolyzer performance targets with project-specific balance-of-plant assumptions, but the distinction between source-derived technology benchmarks, screening calculations, and independently validated engineering quantities can become unclear. This case study develops a reproducible screening mini-FEED workflow for a nominal 3,000 kg/day proton-exchange-membrane (PEM) water-electrolysis facility and audits its own engineering limits. The workflow integrates electrolysis stoichiometry, preliminary water handling, hydrogen compression, process-safety documentation, and discounted lifecycle hydrogen-cost screening. Public U.S. Department of Energy PEM technology status/target combinations are kept separate from project-authored installation, availability, electricity-price, and equipment assumptions. The original constant-property three-stage hydrogen-compression screen for 31 to 351 bar predicted 1.3059 kWh/kg H2. An independent CoolProp 8.0.0 real-fluid calculation on the exact same staging, intercooling, and efficiency basis predicted 1.3986 kWh/kg, 7.10% higher, while a separate Peng–Robinson DWSIM comparison on a matched 20-to-200-bar basis differed from the simplified equation by 2.23%. A discounted 20-year lifecycle model exactly reproduces the original annualized-cost result when degradation and replacements are disabled. At the DOE 2026-target technology combination and a project scenario electricity price of USD 0.03/kWh, adding one screened stack replacement increases modeled LCOH from USD 1.9446 to 1.9748/kg, and adding the DOE degradation trajectory increases it to USD 2.0383/kg. A seeded 2,000-point Latin-hypercube exploration of declared technology/economic bounds gives a sampled LCOH median of USD 3.843/kg and a 5th–95th sampled range of USD 2.117–5.498/kg; these are design-space statistics, not probabilistic confidence intervals. Electricity price is the dominant monotonic driver within the chosen ranges. The study demonstrates a reproducibility and verification framework rather than a bankable cost estimate, and it identifies several original screening results—including a system electrical-minus-LHV quantity and associated heat-exchanger area—as insufficiently validated for publication-level design claims.

**Keywords:** PEM electrolysis; green hydrogen; mini-FEED; balance of plant; hydrogen compression; techno-economic analysis; degradation; validation and verification; reproducibility; sensitivity analysis

---

## 1. Introduction
PEM water electrolysis is being developed for low-carbon hydrogen production because it can operate at high current density, respond dynamically, and produce high-purity hydrogen. At the same time, reported hydrogen costs and preliminary plant designs are highly sensitive to the assumed electricity price, electrolyzer cost, efficiency, availability, degradation, stack life, and downstream process boundary.

The U.S. Department of Energy (DOE) publishes PEM stack and system status/target values to guide technology development. DOE also provides the H2A framework to improve transparency and comparability in hydrogen-production economic analysis. These resources are valuable for early-stage studies, but technology targets are not vendor quotations and should not be combined with project assumptions without preserving provenance.

Recent literature reinforces the importance of this distinction. Hancke, Holm and Ulleberg examined the tradeoff between conventional-pressure PEM electrolysis followed by mechanical compression and higher-pressure PEM operation. Degradation-aware techno-economic studies have shown that voltage degradation, hydrogen yield, stack lifetime, and replacement timing can influence LCOH. Recent replacement-optimization work likewise demonstrates that degradation assumptions can shift economically preferred replacement timing. A 2025 review of electrolyzer techno-economics emphasizes the dominant role of electricity cost and the importance of site- and scenario-specific assumptions.

This study does not propose a new PEM electrochemical model or claim a novel LCOH methodology. Instead, it asks a narrower engineering-methods question:

> **How much confidence can be placed in a preliminary 3,000 kg/day PEM mini-FEED screening package when its process calculations, hydrogen-compression model, degradation/replacement economics, assumptions, and failure modes are made reproducible and independently cross-checked?**

The contribution is therefore an auditable integration framework with explicit claim boundaries, cross-model validation, negative controls, lifecycle degradation/replacement treatment, and bounded scenario sensitivity.

---

## 2. Scope and Design Basis

### 2.1 Nominal production basis
The nominal facility produces:

- hydrogen: 3,000 kg/day = 125 kg/h;
- oxygen byproduct from electrolysis stoichiometry: 1,000 kg/h;
- stoichiometric water consumption: 1,125 kg/h.

A project-authored 15% water-makeup allowance increases the screening makeup-water flow to 1,293.75 kg/h. This allowance is not a vendor or DOE value.

### 2.2 Public technology benchmarks
The publication-upgrade model evaluates the DOE PEM technology combinations summarized in Table 1.

| Technology case | System SEC, kWh/kg H2 | System CAPEX, USD/kW | Stack CAPEX, USD/kW | Degradation, mV/kh | Stack life, h |
|---|---:|---:|---:|---:|---:|
| DOE 2022 status | 55 | 1,000 | 450 | 4.8 | 40,000 |
| DOE 2026 target | 51 | 250 | 100 | 2.3 | 80,000 |
| DOE ultimate | 46 | 150 | 50 | 2.0 | 80,000 |

These combinations are used as public technology guideposts. They are not claimed as achieved performance for the hypothetical facility.

### 2.3 Project-authored assumptions
The base screening assumptions include:

- availability: 90%;
- electricity price: USD 0.03/kWh in the benchmark case;
- installation factor: 1.80 applied to uninstalled electrolyzer-system CAPEX;
- fixed O&M: 2% of installed electrolyzer-system CAPEX per year;
- water price: USD 2/m3;
- real discount rate used in the screen: 8%;
- project life: 20 years;
- downstream product compression: 31 to 351 bar(abs);
- three equal pressure-ratio compression stages;
- idealized intercooling to 313.15 K;
- compressor isentropic efficiency: 75%.

The economic model is intentionally simpler than a complete DOE H2A case. Taxes, depreciation, incentives, debt/equity structure, construction schedule, detailed working capital, and several downstream capital items are excluded.

---

## 3. Process Screening Methods

### 3.1 Electrolysis material balance
For water electrolysis,

2 H2O -> 2 H2 + O2.

The screening model therefore uses 9 kg stoichiometric water and 8 kg oxygen byproduct per kilogram of hydrogen.

### 3.2 System electrical benchmark
For a selected system specific electricity consumption (SEC),

P_system = m_dot_H2 × SEC.

At 125 kg/h and 51 kWh/kg H2, the screening electrical input is 6.375 MW.

The original portfolio model subtracted hydrogen lower-heating-value energy from this system electrical input and reported 2.209 MW as “preliminary heat rejection.” The publication audit corrects that interpretation. Because the DOE SEC is a **system-level** benchmark and the target table does not define a product-delivery pressure that allows precise allocation of all auxiliary loads, the electrical-minus-LHV difference is retained only as a **system-level non-H2 energy upper-bound screen**. It is not treated as a validated electrolyzer cooling duty.

Consequently, the original 184.1 m2 heat-exchanger area derived from that quantity is supplemental only and is excluded from headline conclusions.

### 3.3 Simplified staged hydrogen compression
The original compressor screen assumes constant (k) and ideal-gas behavior. With (N) equal-ratio stages and perfect intercooling,

r_s = (P_out/P_in)^(1/N)

and the per-stage isentropic-efficiency-adjusted work is calculated from the conventional ideal-gas compressor relation. The three stage works are summed and converted to kWh/kg H2.

For the original 31-to-351-bar case, the screen gives:

- equal stage pressure ratio: 2.24551;
- specific work: 1.305856 kWh/kg H2;
- shaft power at 125 kg/h: 163.232 kW.

A same-basis ideal-isothermal lower-bound calculation gives 0.87057 kWh/kg H2, so the modeled screen is 1.50 times the thermodynamic minimum. The lower bound is a physical sanity check, not a prediction of commercial compressor performance.

### 3.4 Water pump and separator screens
The original water pump and hydrogen separator calculations are retained as preliminary portfolio calculations but are not central publication results. The pump is a hydraulic screen based on a specified head and efficiency. The separator diameter is a gas-disengagement screen based on an assumed superficial-gas-velocity limit. Neither calculation constitutes vendor sizing, mechanical design, relief design, or rigorous droplet-separation validation.

---

## 4. Independent Verification and Validation

### 4.1 Accounting closure
The original model annualized installed CAPEX with a capital-recovery factor and divided annual cost by annual hydrogen output.

The publication upgrade implements a discounted present-value form:

LCOH = PV(costs) / PV(H2 production).

When stack degradation and replacement are disabled and all other assumptions are held equal, the two methods return:

- original annualized screen: USD 1.9446404436/kg;
- discounted-PV model: USD 1.9446404436/kg;
- relative difference: approximately (2.3 	imes 10^{-16}).

This exact closure verifies that the lifecycle extension does not alter the original accounting by construction.

### 4.2 Independent DWSIM matched-basis compressor check
A separate validated DWSIM 10.2.3 workflow provides a Peng–Robinson hydrogen-compression result for:

- 3,000 kg/day H2;
- 20 to 200 bar;
- 308.15 K inlet;
- one stage;
- 75% isentropic efficiency.

The mini-FEED constant-(k) equation was rerun on this exact basis.

| Method | Duty, kW |
|---|---:|
| Mini-FEED constant-(k) equation | 192.136 |
| DWSIM Peng–Robinson | 196.525 |
| Independent NIST-Shomate screen used in DWSIM validation | 193.925 |

The mini-FEED equation is 2.23% below DWSIM; DWSIM is 1.34% above the independent NIST-Shomate screen.

The DWSIM workflow also preserves a negative control in which the simulator reports solver success while a misconfigured “compressor” actually decreases pressure and returns negative duty. This demonstrates that convergence is not equivalent to physical validity.

The matched-basis comparison validates the simplified compressor equation as a screening relation. It does not directly validate the original 31-to-351-bar staging choice.

### 4.3 Exact-basis CoolProp real-fluid validation
A second, isolated validation environment uses CoolProp 8.0.0. For each original compression stage:

1. inlet (h) and (s) are calculated from (T,P);
2. isentropic outlet enthalpy is obtained at the next pressure and constant entropy;
3. the enthalpy rise is divided by the 75% isentropic efficiency;
4. actual discharge temperature is calculated from (P,h);
5. the stream is ideally intercooled to 313.15 K before the next stage.

The exact original design-basis comparison is:

| Quantity | Constant-(k) screen | CoolProp real-fluid |
|---|---:|---:|
| Specific work, kWh/kg H2 | 1.305856 | 1.398619 |
| Shaft power at 125 kg/h, kW | 163.232 | 174.827 |

The real-fluid result is 7.10% higher than the simplified screen. The validation criterion declared before the calculation was an absolute difference below 10%.

CoolProp stage discharge temperatures are 422.25, 422.88, and 424.18 K. Compressibility factor increases from approximately 1.018 at the first-stage inlet to 1.161 at the final discharge.

All states are far above hydrogen's 33.14 K critical temperature; CoolProp therefore labels them supercritical. An initial automated test incorrectly required the literal phase label “gas” and failed. The test was corrected to require single-phase states above the critical temperature with no liquid/two-phase state. The numerical agreement criterion was not changed.

### 4.4 Reproducibility tests
The core model and publication-upgrade code run in a clean standard-library Python environment.

Current test status:

- normal core/publication environment: 27/27 tests passed;
- fresh standard-library venv: 27/27 tests passed;
- isolated CoolProp publication-validation environment: 6/6 tests passed.

The validation dependency is intentionally separated from the core model.

---

## 5. Degradation-Aware Lifecycle Cost Method

### 5.1 Stack degradation conversion
The DOE degradation metric is specified in mV per 1,000 operating hours. A voltage rise is converted to incremental ideal cell electrical energy through Faraday's law:

Delta SEC = Delta V × 2F / (3.6e6 × M_H2).

This gives 26.590354 kWh/kg H2 per cell volt.

The model uses the voltage degradation rate only as a screened energy penalty. It does not model catalyst-specific degradation modes, membrane damage, current redistribution, gas crossover, or a vendor control strategy.

### 5.2 Operational boundaries
Two bounding interpretations are evaluated.

**Constant-production boundary:** hydrogen rate remains fixed while the model permits electricity use to increase as voltage rises.

**Fixed-electrolyzer-power boundary:** initial rated electrolysis power is fixed; as effective SEC rises, hydrogen production decreases.

These are scenario boundaries, not forecasts of actual plant control.

### 5.3 Stack replacement
When cumulative operating hours reach the selected DOE stack lifetime, the model applies a screened stack replacement cost:

replacement cost = rated electrolyzer kW × DOE stack CAPEX [USD/kW].

Replacement is discounted at its modeled occurrence time.

---

## 6. Lifecycle Results

### 6.1 DOE technology-status/target combinations
Table 4 reports constant-production degradation results.

| Electricity price, USD/kWh | DOE 2022 status | DOE 2026 target | DOE ultimate |
|---:|---:|---:|---:|
| 0.03 | 3.773 | 2.038 | 1.701 |
| 0.05 | 4.947 | 3.127 | 2.684 |
| 0.07 | 6.120 | 4.215 | 3.667 |

Values are modeled discounted lifecycle LCOH in USD/kg H2 under the project's stated finance, installation, water, BOP, and compression assumptions.

The fixed-power degradation boundary is slightly more costly because degradation reduces hydrogen output at constant rated electrolysis power. At USD 0.03/kWh, the corresponding results are USD 3.857, 2.053, and 1.708/kg for the DOE 2022, 2026-target, and ultimate combinations.

These values are screening outputs, not forecasts of market hydrogen price and not equivalent to a complete H2A case.

### 6.2 Degradation and replacement decomposition
For the DOE 2026-target technology combination at USD 0.03/kWh:

| Model layer | LCOH, USD/kg H2 |
|---|---:|
| No modeled replacement or degradation | 1.94464 |
| One screened stack replacement, no degradation | 1.97481 |
| Replacement + DOE 2.3 mV/kh degradation | 2.03832 |

The screened replacement adds USD 0.03017/kg and the degradation energy effect adds USD 0.06350/kg, for a combined increase of USD 0.09368/kg under this model.

This result is scenario-specific. It should not be generalized to other electricity prices, stack designs, degradation trajectories, or replacement policies.

---

## 7. Sensitivity and Robustness

### 7.1 One-at-a-time analysis
One-factor-at-a-time sensitivity was evaluated around the DOE 2026-target case.

| Parameter range | LCOH span across endpoints, USD/kg |
|---|---:|
| Electricity price, 0.02–0.08 USD/kWh | 3.265 |
| System CAPEX, 150–1,000 USD/kW | 1.206 |
| System SEC, 46–55 kWh/kg | 0.338 |
| Availability, 0.60–0.95 | 0.174 |
| Stack CAPEX, 50–450 USD/kW | 0.121 |
| Installation factor, 1.50–2.00 | 0.099 |
| Degradation, 2.0–4.8 mV/kh | 0.077 |
| Stack lifetime, 40,000–80,000 h | 0.036 |

Within these specific bounds, electricity price and system CAPEX dominate the local cost span. The result is consistent with the broader TEA literature but does not establish universal parameter importance.

### 7.2 Bounded Latin-hypercube exploration
A seeded 2,000-point Latin-hypercube design explores:

DOE-anchored technology bounds:
- system SEC: 46–55 kWh/kg;
- system CAPEX: 150–1,000 USD/kW;
- stack CAPEX: 50–450 USD/kW;
- stack lifetime: 40,000–80,000 h;
- degradation: 2.0–4.8 mV/kh.

Project-authored scenario bounds:
- electricity price: USD 0.02–0.08/kWh;
- availability: 0.60–0.95;
- installation factor: 1.50–2.00.

The sampled LCOH distribution in this **design space** is:

- minimum: USD 1.395/kg;
- 5th percentile: USD 2.117/kg;
- median: USD 3.843/kg;
- 95th percentile: USD 5.498/kg;
- maximum: USD 6.637/kg.

These are **not probability or confidence statements** because the parameter ranges are not calibrated distributions.

Spearman rank correlation with LCOH is highest for:

- electricity price: +0.904;
- system CAPEX: +0.372;
- system SEC: +0.172;
- availability: −0.100.

The low global rank coefficient for degradation in this broad design space should not be interpreted as degradation being intrinsically unimportant. It reflects the selected ranges and the much larger absolute cost leverage of electricity and system CAPEX in this model.

---

## 8. Safety and Standards Context
The current standards review identifies:

- ISO 22734-1:2025, *Hydrogen generators using water electrolysis — Part 1: Safety*;
- NFPA 2:2026, *Hydrogen Technologies Code*, including hydrogen-generation-system provisions.

The existing project P&ID-level schematic, HAZOP screen, controls narrative, and PSSR checklist demonstrate preliminary process-safety thinking only.

The work does **not** claim:

- ISO 22734-1 compliance;
- NFPA 2 compliance;
- hazardous-area classification;
- relief-device sizing;
- separation-distance compliance;
- pressure-vessel mechanical design;
- SIL allocation;
- fire-protection design;
- AHJ approval.

A real project would require current jurisdiction-specific code identification, vendor documentation, mechanical and relief design, ventilation/detection basis, electrical classification, fire protection, materials review, and owner/AHJ multidisciplinary review.

---

## 9. Discussion

### 9.1 What the validation changes
The publication audit materially changes the interpretation of the original portfolio package.

First, the actual-basis CoolProp comparison shows that the constant-(k) compressor equation is useful for screening but underpredicts work by approximately 7.1% on the selected high-pressure case. That discrepancy is small enough for the predeclared screening agreement criterion but large enough that a detailed design or economic model should use a real-fluid method or vendor map.

Second, the system-electrical-minus-H2-LHV quantity cannot be defended as a dedicated electrolyzer cooling load. That result and its derived HX area are therefore demoted from headline design outputs.

Third, the lifecycle analysis shows that the original USD 1.9446/kg benchmark case is internally reproducible but incomplete. Adding DOE-target stack replacement and degradation increases the modeled cost to USD 2.0383/kg at the same USD 0.03/kWh electricity assumption.

Fourth, the broad sensitivity study confirms that electricity-price assumptions can overwhelm relatively small differences in degradation within the declared target-era parameter ranges. This supports the literature's emphasis on electricity procurement and regional/site conditions.

### 9.2 Compression boundary
The DOE PEM system-target table does not state a delivered hydrogen pressure that would allow this study to assign the 31-to-351-bar product-compression duty inside or outside the published system SEC with certainty. The report therefore keeps downstream compression explicit and separate.

This conservative boundary is preferable to silently double counting or silently excluding compression.

### 9.3 Nature of the contribution
The project does not introduce a new compressor equation, new electrolysis mechanism, or new economic theory. Its potential publication value lies in the integration of:

- mini-FEED engineering deliverables;
- explicit provenance;
- cross-model compressor V&V;
- a physics-failure negative control;
- degradation/replacement lifecycle screening;
- reproducible sensitivity artifacts;
- claim-by-claim boundary control.

The appropriate product is therefore an open engineering methods/case-study report or preprint rather than a claim of fundamental electrolysis novelty.

---

## 10. Limitations and Threats to Validity
1. **No vendor stack curve.** DOE technology targets are used as public guideposts.
2. **No dynamic electrolyzer model.** Turndown, start/stop cycling, renewable intermittency, and degradation under dynamic loading are excluded.
3. **Simplified lifecycle finance.** The model is not a full H2A implementation and excludes taxes, incentives, depreciation, debt/equity, detailed construction schedule, and several BOP capital categories.
4. **Compression is screening-level.** CoolProp improves the thermodynamic check, but no compressor map, volumetric efficiency, leak loss, mechanical limit, driver efficiency, or commercial staging optimization is included.
5. **Ideal intercooling.** Each compression stage is reset to 313.15 K without a detailed intercooler model.
6. **Product-pressure boundary ambiguity.** DOE system SEC is not used to infer an undocumented delivered-pressure boundary.
7. **Heat-rejection result demoted.** The original 2.209 MW electrical-minus-LHV difference is not a validated heat-exchanger duty.
8. **Separator result supplemental.** The 0.515 m diameter is only a superficial-velocity gas-disengagement screen.
9. **Water system simplified.** Water purification rejects, pretreatment energy, deionizer replacement, and detailed water quality are excluded.
10. **Scenario percentiles are not probabilities.** LHS bounds are partly DOE-anchored and partly project-authored.
11. **Safety review is contextual.** No clause-by-clause ISO/NFPA compliance review has been performed.
12. **No external peer review.** All current validation is computational, literature-based, or cross-model; publication quality is still under internal audit.

---

## 11. Reproducibility and Data/Code Availability
The core project is deterministic and standard-library Python.

Primary scripts:
- `src/mini_feed.py`
- `src/publication_upgrade.py`
- `src/generate_publication_figures.py`

Optional real-fluid validation:
- `src/coolprop_compressor_validation.py`
- `requirements-publication-validation.txt`

Validation:
- core/publication suite: 27/27 tests passed in both normal and fresh standard-library environments;
- CoolProp real-fluid validation: 6/6 tests passed in an isolated validation environment.

Machine-readable publication artifacts include:
- `artifacts/publication_upgrade_summary.json`
- `artifacts/publication_doe_lifecycle_scenarios.csv`
- `artifacts/publication_oat_sensitivity.csv`
- `artifacts/publication_lhs_sensitivity.csv`
- `artifacts/coolprop_actual_basis_compressor_validation.json`
- `artifacts/publication_claim_ledger.csv`

Vector figures:
- `figures/publication_lifecycle_lcoh.svg`
- `figures/publication_oat_tornado.svg`
- `figures/publication_sensitivity_rank.svg`
- `figures/publication_compressor_validation.svg`
- `figures/publication_actual_basis_realfluid.svg`

A public repository has not been released. No DOI or public archival identifier is claimed.

---

## 12. Conclusions
A screening mini-FEED for a 3,000 kg/day PEM hydrogen facility can be made substantially more defensible by separating source-derived technology targets from project assumptions and by independently validating the equations that most affect engineering interpretation.

The original constant-(k) hydrogen compressor model predicts 1.3059 kWh/kg for 31-to-351-bar three-stage compression. An exact-basis CoolProp real-fluid calculation predicts 1.3986 kWh/kg, 7.1% higher, while a separate matched-basis DWSIM/NIST comparison supports the simplified equation within a few percent under a different pressure case. These results justify the simple equation as a screening tool but not as detailed compressor design.

A degradation/replacement-aware discounted lifecycle model exactly closes to the original USD 1.9446/kg benchmark when those extensions are disabled. Under the DOE 2026-target technology combination and the project's USD 0.03/kWh electricity scenario, one screened replacement plus degradation raises modeled LCOH to USD 2.0383/kg. In both local and global sensitivity analyses, electricity price is the dominant cost driver over the selected ranges.

The publication audit also removes unsupported design interpretations: system electrical input minus hydrogen LHV is not treated as a validated cooling duty, and derived heat-exchanger/separator sizes remain supplemental screens.

The resulting contribution is a reproducible engineering V&V framework for preliminary PEM hydrogen studies. It is not a bankable feasibility study, code-compliant design, or substitute for vendor data and formal multidisciplinary engineering review.

---

## References

1. U.S. Department of Energy, Hydrogen and Fuel Cell Technologies Office. *Technical Targets for Proton Exchange Membrane Electrolysis*. Accessed 2026-08-30.
2. U.S. Department of Energy, Hydrogen and Fuel Cell Technologies Office. *H2A Production Analysis / H2A Analysis*. Accessed 2026-08-30.
3. International Organization for Standardization. ISO 22734-1:2025, *Hydrogen generators using water electrolysis — Part 1: Safety*. 2025.
4. National Fire Protection Association. NFPA 2:2026, *Hydrogen Technologies Code*. 2026.
5. Hancke, R., Holm, T., Ulleberg, Ø. “The case for high-pressure PEM water electrolysis.” *Energy Conversion and Management* 261 (2022): 115642. DOI: 10.1016/j.enconman.2022.115642.
6. “Techno-economic analysis with electrolyser degradation modelling in green hydrogen production scenarios.” *International Journal of Hydrogen Energy* 106 (2025): 80–95. DOI: 10.1016/j.ijhydene.2025.01.359.
7. Arnold et al. “Cost-optimized replacement strategies for water electrolysis systems affected by degradation.” *Energy Conversion and Management: X* 28 (2025): 101261. DOI: 10.1016/j.ecmx.2025.101261.
8. Aminaho et al. “Techno-economic assessments of electrolyzers for hydrogen production.” *Applied Energy* 399 (2025): 126515. DOI: 10.1016/j.apenergy.2025.126515.
9. Bell, I.H., Wronski, J., Quoilin, S., Lemort, V. “Pure and Pseudo-pure Fluid Thermophysical Property Evaluation and the Open-Source Thermophysical Property Library CoolProp.” *Industrial & Engineering Chemistry Research* 53(6) (2014): 2498–2508. DOI: 10.1021/ie4033999.
10. NIST Chemistry WebBook. Hydrogen thermophysical data used in the independent DWSIM-MCP compressor-duty reconciliation.
11. DWSIM 10.2.3 official MCP validation artifacts preserved in the associated engineering-automation project workspace.

---

## Internal preprint audit note
This document is deliberately marked **DRAFT — NOT YET PREPRINT-READY**. The next audit must verify:
- all manuscript claims against `artifacts/publication_claim_ledger.csv`;
- final artifact hashes/manifest;
- clean-environment results after the latest validation additions;
- figure captions and table values against machine-readable outputs;
- complete reference bibliographic metadata;
- absence of accidental code-compliance or bankable-cost language;
- release authorship/citation/license decisions before public dissemination.
