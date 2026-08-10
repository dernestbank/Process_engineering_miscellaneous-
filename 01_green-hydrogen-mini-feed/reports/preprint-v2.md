# PUBLICATION CANDIDATE v2 — INTERNAL REVIEW

# Reproducible Mini-FEED Screening for a 3,000 kg d⁻¹ PEM Electrolysis Plant: Compressor Verification and Degradation-Aware Lifecycle Costing

**Version:** 2.0, 2026-08-30  
**Publication status:** Internal publication candidate; final release audit pending  
**Scope:** Reproducible screening study. Not a vendor design, EPC estimate, code-compliance package, bankable feasibility study, or operating-plant report.

## Abstract

Early-stage hydrogen studies often combine public electrolyzer targets with project-specific process and economic assumptions, making it difficult to distinguish benchmark values from calculated plant quantities and to judge whether simplified balance-of-plant models remain physically credible. This study develops and audits a reproducible screening mini-FEED for a nominal 3,000 kg d⁻¹ proton-exchange-membrane (PEM) water-electrolysis plant. The contribution is methodological rather than electrochemical: explicit source/assumption separation, independent compressor verification, degradation/replacement-aware lifecycle costing, negative-control evidence, and bounded sensitivity analysis are integrated into one traceable workflow.

The original three-stage constant-(k) hydrogen-compression screen, from 31 to 351 bar(abs) with ideal intercooling to 313.15 K and 75% isentropic efficiency, predicts 1.3059 kWh kg⁻¹ H₂. An independent CoolProp 8.0.0 real-fluid calculation on the identical staging basis predicts 1.3986 kWh kg⁻¹, 7.10% higher. A separate Peng–Robinson DWSIM validation on a matched 20-to-200-bar case differs from the simplified equation by 2.23%, while a deliberately misconfigured DWSIM case demonstrates that solver convergence alone is insufficient for process validity. A discounted 20-year lifecycle model reproduces the original annualized LCOH exactly when degradation and stack replacement are disabled. Under the U.S. DOE 2026-target PEM technology combination and a project scenario electricity price of USD 0.03 kWh⁻¹, one screened stack replacement increases modeled LCOH from USD 1.9446 to 1.9748 kg⁻¹ H₂, and adding the DOE degradation trajectory increases it to USD 2.0383 kg⁻¹. A deterministic 2,000-point Latin-hypercube exploration of declared technology/economic bounds gives a sampled median of USD 3.843 kg⁻¹ and a sampled 5th–95th range of USD 2.117–5.498 kg⁻¹; these are design-space statistics, not probability intervals. Electricity price is the dominant monotonic driver within the selected ranges.

The publication audit also removes unsupported interpretations from the original portfolio version: electrical input minus hydrogen LHV is retained only as a system-level non-H₂ energy screen, not a validated cooling duty, and the associated heat-exchanger and separator sizes are supplemental. The resulting package demonstrates how a preliminary hydrogen mini-FEED can be made auditable without presenting screening calculations as detailed engineering.

**Keywords:** PEM electrolysis; green hydrogen; mini-FEED; balance of plant; hydrogen compression; techno-economic analysis; degradation; verification and validation; reproducibility; sensitivity analysis

---

## 1. Introduction

PEM water electrolysis is attractive for low-carbon hydrogen production because it combines high current density, rapid dynamic response, and high hydrogen purity. Its project economics, however, depend strongly on system efficiency, electricity price, capital cost, utilization, stack degradation, replacement policy, and the pressure boundary at which hydrogen is considered a finished product.

The U.S. Department of Energy (DOE) publishes PEM stack/system status and target values as technology-development guideposts [1]. DOE explicitly cautions that the target combinations should be met simultaneously and are not isolated guarantees. DOE's H2A framework separately emphasizes transparent process assumptions and consistent discounted-cash-flow analysis [2]. These principles motivate a strict separation in this work between:

1. **source-derived technology benchmarks**;
2. **project-authored engineering/economic assumptions**;
3. **calculated screening results**; and
4. **independently verified quantities**.

The underlying engineering questions are not new. Hancke, Holm, and Ulleberg [5] analyzed the tradeoff between conventional-pressure PEM electrolysis plus mechanical compression and higher-pressure PEM operation. Campbell-Stanway, Becerra, and Prabhu [6] incorporated electrolyzer degradation into techno-economic scenarios and reported measurable LCOH/yield impacts. Arnold et al. [7] showed that degradation assumptions materially affect cost-optimal stack replacement timing. A recent electrolyzer TEA review by Aminaho et al. [8] identifies electricity cost as the dominant LCOH contribution across the technologies reviewed.

Accordingly, this work does **not** claim novelty in hydrogen compression, degradation economics, or LCOH calculation. The contribution is narrower:

> **A reproducible engineering case study that tests whether a preliminary PEM mini-FEED remains technically defensible when its assumptions, simplified equations, lifecycle extensions, negative controls, and release artifacts are subjected to explicit verification and claim-level traceability.**

### 1.1 Research questions

The study addresses four questions:

**RQ1.** Does the simplified staged hydrogen-compression equation remain within a predeclared engineering tolerance when checked against independent real-fluid and process-simulation models?

**RQ2.** Can a discounted lifecycle extension reproduce the original annualized screening economics before degradation/replacement terms are added?

**RQ3.** How do DOE status/target technology combinations and declared economic assumptions shift modeled lifecycle hydrogen cost?

**RQ4.** Which original mini-FEED outputs remain suitable for publication-level interpretation, and which must be demoted to supplemental screening results after technical audit?

### 1.2 Contribution boundary

The study is intended as an engineering methods/reproducibility case study. It is not:

- a new PEM polarization or degradation model;
- a compressor vendor selection;
- a full DOE H2A implementation;
- an EPC estimate;
- a process-safety/code-compliance package;
- a bankable feasibility study;
- evidence from an operating hydrogen plant.

A literature-positioning matrix is maintained in `docs/LITERATURE_COMPARISON.md`.

---

## 2. Design Basis and Accounting Boundaries

### 2.1 Nominal production basis

The nominal hydrogen production rate is

[
dot m_{H_2}=3000 mathrm{kg,d^{-1}}=125 mathrm{kg,h^{-1}}.
]

For

[
2H_2O ightarrow 2H_2 + O_2,
]

the stoichiometric screening flows are:

- (H_2): 125 kg h⁻¹;
- (O_2): 1,000 kg h⁻¹;
- stoichiometric (H_2O): 1,125 kg h⁻¹.

A project-authored 15% makeup factor raises the water screen to 1,293.75 kg h⁻¹. This factor is an explicit design allowance, not a DOE or vendor value.

### 2.2 DOE technology guideposts

Table 1 contains the DOE PEM combinations used in the lifecycle scenarios [1].

**Table 1. DOE PEM technology guideposts used as public scenario inputs.**

| Technology case | System SEC (kWh kg⁻¹ H₂) | System uninstalled CAPEX (USD kW⁻¹) | Stack CAPEX (USD kW⁻¹) | Degradation (mV kh⁻¹) | Stack life (h) |
|---|---:|---:|---:|---:|---:|
| 2022 status | 55 | 1,000 | 450 | 4.8 | 40,000 |
| 2026 target | 51 | 250 | 100 | 2.3 | 80,000 |
| Ultimate | 46 | 150 | 50 | 2.0 | 80,000 |

The project treats these as **guideposts only**. No scenario is represented as achieved plant or vendor performance.

### 2.3 Project-authored assumptions

The baseline screening assumptions are:

| Parameter | Value | Classification |
|---|---:|---|
| Availability | 0.90 | project scenario |
| Electricity price | USD 0.03 kWh⁻¹ | project scenario |
| Installation factor | 1.80 | project screen |
| Fixed O&M | 2% installed electrolyzer-system CAPEX y⁻¹ | project screen |
| Water price | USD 2 m⁻³ | project scenario |
| Real discount rate | 8% | project scenario |
| Project life | 20 y | project scenario |
| Compressor suction pressure | 31 bar(abs) | project basis |
| Compressor discharge pressure | 351 bar(abs) | project basis |
| Compressor stages | 3 | project basis |
| Interstage inlet temperature | 313.15 K | idealized project basis |
| Isentropic efficiency | 0.75 | project screen |

### 2.4 Energy and delivery boundary

The DOE target table reports a system SEC but does not state a product-delivery pressure that allows this study to determine whether the specific 31-to-351-bar delivery compression step is included in that target boundary. The publication model therefore keeps:

- **electrolyzer-system SEC**, and
- **downstream product compression**

as separate modeled quantities.

This choice avoids silently double counting or silently omitting compression.

---

## 3. Screening Process Model

### 3.1 System electrical input

For hydrogen rate (dot m_{H_2}) and system SEC (e_s),

[
P_s=dot m_{H_2}e_s.
]

At 125 kg h⁻¹ and 51 kWh kg⁻¹ H₂,

[
P_s=6.375 mathrm{MW}.
]

The original portfolio version also computed

[
P_s-dot m_{H_2}LHV_{H_2}=2.209 mathrm{MW}.
]

The publication audit changes the interpretation of this quantity. It is retained only as a **system-level non-H₂ energy upper-bound screen**. It is **not** assigned as a validated electrolyzer cooling duty because system SEC contains balance-of-system effects whose thermal partition is not resolved by the model.

Therefore the original 184.1 m² heat-exchanger screen derived from this energy difference is supplemental and excluded from headline results.

### 3.2 Constant-(k) staged compressor screen

For (N) equal-ratio stages,

[
r_s=left(rac{P_2}{P_1}ight)^{1/N}.
]

The constant-(k), ideal-gas, ideal-intercooling specific work is

[
w_c =
Nrac{k}{k-1}RT_1
rac{r_s^{(k-1)/k}-1}{eta_s}.
]

For the baseline:

- (P_1=31) bar(abs);
- (P_2=351) bar(abs);
- (N=3);
- (T_1=313.15) K before each stage;
- (eta_s=0.75);
- (k=1.40).

The model gives:

[
r_s=2.24551,
]

[
w_c=1.305856 mathrm{kWh,kg^{-1} H_2},
]

and at 125 kg h⁻¹:

[
P_c=163.232 mathrm{kW}.
]

A same-basis ideal-isothermal lower bound is

[
w_{iso}=RTln(P_2/P_1)=0.87057 mathrm{kWh,kg^{-1}},
]

so the simplified screen is 1.50 times the theoretical minimum.

### 3.3 Supplemental pump and separator calculations

The DI-water pump calculation is a hydraulic screen based on stated head and efficiency. The hydrogen separator diameter is a superficial-gas-velocity screen.

These quantities remain in the engineering package but are **not** treated as central publication results because the study does not include vendor curves, droplet-size/Souders-Brown validation, mechanical design, or relief-system design.

---

## 4. Verification and Validation

### 4.1 Verification matrix

**Table 2. Verification and validation layers.**

| Layer | Question | Evidence | Acceptance / result |
|---|---|---|---|
| Stoichiometric/unit checks | Do fundamental balances/units close? | automated core tests | pass |
| Economic-method closure | Does lifecycle PV costing reproduce original annualized case when extensions are disabled? | `publication_upgrade_summary.json` | relative error < (10^{-12}); pass |
| Thermodynamic lower bound | Does compressor work exceed ideal-isothermal minimum? | publication upgrade | 1.3059 > 0.8706 kWh kg⁻¹; pass |
| Matched DWSIM comparison | Does simplified equation agree with independent Peng–Robinson model on identical 20→200 bar basis? | sibling DWSIM project | −2.23%; pass |
| DWSIM negative control | Can a solver-success case still be physically invalid? | sibling DWSIM artifact | yes; physical gate rejects it |
| Exact-basis real-fluid comparison | Does original 31→351 bar screen agree with CoolProp within predeclared 10% tolerance? | `coolprop_actual_basis_compressor_validation.json` | +7.10%; pass |
| Core clean environment | Can core model reproduce without third-party packages? | fresh venv | 27/27 tests pass |
| Optional property environment | Does independent real-fluid validation reproduce in pinned environment? | CoolProp 8.0.0 venv | 6/6 tests pass |

### 4.2 DWSIM matched-basis cross-check

A separate DWSIM 10.2.3 workflow uses Peng–Robinson thermodynamics for a matched case:

- 3,000 kg d⁻¹ H₂;
- 20→200 bar;
- 308.15 K;
- one stage;
- 75% isentropic efficiency.

**Table 3. Matched-basis compressor comparison.**

| Method | Shaft duty (kW) |
|---|---:|
| Mini-FEED constant-(k) | 192.136 |
| DWSIM Peng–Robinson | 196.525 |
| Independent NIST-Shomate screen | 193.925 |

The mini-FEED result is 2.23% below DWSIM. DWSIM is 1.34% above the independent NIST-Shomate screen.

The DWSIM workflow also retains a deliberately misconfigured case in which the simulator reports solver success while outlet pressure falls below inlet pressure and compressor duty becomes negative. The case is rejected by independent engineering gates. This is retained as negative evidence that convergence is necessary but not sufficient.

![Matched-basis compressor comparison](../figures/publication_compressor_validation.svg)

**Figure 1.** Matched-basis compressor cross-validation. Values are calculated/simulated, not vendor data.

### 4.3 Exact-basis CoolProp validation

The original 31-to-351-bar basis is independently recalculated using CoolProp 8.0.0 [9]. At each stage:

1. inlet enthalpy and entropy are evaluated at (T_1,P_1);
2. isentropic outlet enthalpy is evaluated at (P_2,s_1);
3. actual enthalpy rise is ((h_{2s}-h_1)/eta_s);
4. actual outlet temperature is evaluated from (P_2,h_2);
5. the stream is ideally intercooled back to 313.15 K before the next stage.

CoolProp predicts 1.398619 kWh kg⁻¹ H₂ versus 1.305856 kWh kg⁻¹ for the constant-(k) screen, a +7.1036% difference.

**Table 4. Exact-basis real-fluid comparison.**

| Quantity | Constant-(k) | CoolProp real-fluid |
|---|---:|---:|
| Specific work (kWh kg⁻¹ H₂) | 1.305856 | 1.398619 |
| Shaft power at 125 kg h⁻¹ (kW) | 163.232 | 174.827 |

CoolProp stage discharge temperatures are 422.25, 422.88, and 424.18 K. The compressibility factor increases from approximately 1.018 at the first-stage inlet to 1.161 at the final discharge.

CoolProp labels the states as supercritical because all temperatures are far above hydrogen's critical temperature. An initial test incorrectly required the literal software phase label “gas” and failed. The physical test was corrected to require states above the critical temperature with no liquid/two-phase condition; the predeclared 10% numerical agreement criterion was not changed.

![Exact-basis real-fluid compressor validation](../figures/publication_actual_basis_realfluid.svg)

**Figure 2.** Original design-basis compressor comparison. The real-fluid result is 7.10% above the simplified constant-(k) screen.

---

## 5. Degradation-Aware Lifecycle Cost Model

### 5.1 Discounted lifecycle formulation

The publication extension calculates

[
LCOH=rac{sum_t C_t(1+r)^{-t}}
{sum_t M_{H_2,t}(1+r)^{-t}},
]

where (C_t) is modeled cost, (M_{H_2,t}) is hydrogen output, and (r) is the project discount rate.

Modeled costs include:

- installed electrolyzer-system CAPEX;
- electrolysis electricity;
- separately modeled downstream compression/pump electricity;
- fixed O&M;
- water;
- screened stack replacement.

The model excludes taxes, depreciation, incentives, debt/equity structure, detailed construction schedule, working capital, detailed water-treatment CAPEX/OPEX, drying/storage CAPEX, and several other project-specific BOP costs. It is therefore not equivalent to H2A [2].

### 5.2 Accounting closure

With degradation and stack replacement disabled, the publication PV model gives:

- original annualized screen: USD 1.9446404436 kg⁻¹ H₂;
- discounted PV model: USD 1.9446404436 kg⁻¹ H₂.

The relative difference is approximately (2.3	imes10^{-16}). This verifies the lifecycle extension against the prior economic screen before new cost mechanisms are introduced.

### 5.3 Degradation conversion

DOE degradation is given in mV kh⁻¹. The model converts voltage rise to an ideal Faradaic electricity increment:

[
Delta e =
Delta V rac{2F}{3.6	imes10^6 M_{H_2}},
]

which equals 26.590354 kWh kg⁻¹ H₂ per cell volt.

Two bounding operating interpretations are retained:

- **constant-production:** hydrogen output remains fixed and electrical consumption increases;
- **fixed-electrolyzer-power:** initial rated electrolysis power is fixed and hydrogen output falls as effective SEC increases.

These are modeling bounds, not predictions of a vendor control strategy.

### 5.4 Stack replacement

A stack replacement is triggered when cumulative modeled operating hours reach the selected DOE stack lifetime. The screened replacement cost is

[
C_{repl}=P_{rated}c_{stack},
]

with DOE stack CAPEX (c_{stack}) in USD kW⁻¹. Replacement costs are discounted at their modeled occurrence time. The model does not optimize replacement timing as Arnold et al. [7] do.

---

## 6. Lifecycle Results

### 6.1 DOE status/target scenarios

**Table 5. Constant-production lifecycle LCOH (USD kg⁻¹ H₂).**

| Electricity price (USD kWh⁻¹) | DOE 2022 status | DOE 2026 target | DOE ultimate |
|---:|---:|---:|---:|
| 0.03 | 3.773 | 2.038 | 1.701 |
| 0.05 | 4.947 | 3.127 | 2.684 |
| 0.07 | 6.120 | 4.215 | 3.667 |

These are modeled scenario outputs under the project finance, installation, water, compression, and availability assumptions.

![Lifecycle LCOH scenarios](../figures/publication_lifecycle_lcoh.svg)

**Figure 3.** Discounted lifecycle LCOH under DOE PEM status/target combinations. DOE values are technology guideposts; electricity price and other project assumptions are scenario inputs.

### 6.2 Replacement and degradation decomposition

At the DOE 2026-target technology combination and USD 0.03 kWh⁻¹:

| Model layer | LCOH (USD kg⁻¹ H₂) | Increment |
|---|---:|---:|
| No replacement/degradation | 1.94464 | — |
| One screened replacement | 1.97481 | +0.03017 |
| Replacement + 2.3 mV kh⁻¹ degradation | 2.03832 | +0.06350 additional |

The combined modeled increase is USD 0.09368 kg⁻¹ H₂. This is a scenario-specific decomposition, not a general degradation penalty.

Campbell-Stanway et al. [6] and Arnold et al. [7] show that degradation/replacement effects depend on degradation magnitude, operation, and replacement strategy. Their studies therefore support including the mechanisms but do not validate the numerical magnitude calculated here.

---

## 7. Sensitivity and Robustness

### 7.1 One-at-a-time sensitivity

One parameter at a time is changed around the DOE 2026-target baseline.

**Table 6. One-at-a-time modeled LCOH span.**

| Parameter range | Endpoint span (USD kg⁻¹ H₂) |
|---|---:|
| Electricity price: 0.02–0.08 USD kWh⁻¹ | 3.265 |
| System CAPEX: 150–1,000 USD kW⁻¹ | 1.206 |
| System SEC: 46–55 kWh kg⁻¹ | 0.338 |
| Availability: 0.60–0.95 | 0.174 |
| Stack CAPEX: 50–450 USD kW⁻¹ | 0.121 |
| Installation factor: 1.50–2.00 | 0.099 |
| Degradation: 2.0–4.8 mV kh⁻¹ | 0.077 |
| Stack lifetime: 40,000–80,000 h | 0.036 |

![One-at-a-time sensitivity](../figures/publication_oat_tornado.svg)

**Figure 4.** One-at-a-time sensitivity around the DOE 2026-target scenario. Endpoints are declared bounds, not statistical confidence intervals.

Within this model and these ranges, electricity and system CAPEX dominate the local cost span. This is directionally consistent with the broader TEA literature, including Aminaho et al. [8], but the ranking is not universal.

### 7.2 Bounded Latin-hypercube exploration

A deterministic 2,000-point Latin-hypercube design uses seed 20260830.

DOE-anchored technology bounds:

- system SEC: 46–55 kWh kg⁻¹;
- system CAPEX: 150–1,000 USD kW⁻¹;
- stack CAPEX: 50–450 USD kW⁻¹;
- stack lifetime: 40,000–80,000 h;
- degradation: 2.0–4.8 mV kh⁻¹.

Project-authored scenario bounds:

- electricity price: 0.02–0.08 USD kWh⁻¹;
- availability: 0.60–0.95;
- installation factor: 1.50–2.00.

Sampled outputs are:

- minimum: USD 1.395 kg⁻¹;
- P05: USD 2.117 kg⁻¹;
- median: USD 3.843 kg⁻¹;
- P95: USD 5.498 kg⁻¹;
- maximum: USD 6.637 kg⁻¹.

Because the parameter ranges are **not calibrated probability distributions**, these percentiles describe only the sampled design space.

Spearman rank correlations with modeled LCOH are:

- electricity price: +0.904;
- system CAPEX: +0.372;
- system SEC: +0.172;
- availability: −0.100.

![Global sensitivity](../figures/publication_sensitivity_rank.svg)

**Figure 5.** Global monotonic sensitivity in the bounded 2,000-point scenario exploration.

---

## 8. Safety and Standards Context

The current standards context includes:

- ISO 22734-1:2025, *Hydrogen generators using water electrolysis — Part 1: Safety* [3];
- NFPA 2:2026, *Hydrogen Technologies Code* [4].

ISO lists ISO 22734:2019 as withdrawn and ISO 22734-1:2025 as the current published standard. NFPA 2:2026 includes dedicated hydrogen-generation-system provisions.

The PFD/P&ID-level drawing, HAZOP screen, controls narrative, and PSSR checklist in the portfolio package demonstrate only preliminary process-safety thinking.

This study does not claim:

- ISO or NFPA compliance;
- hazardous-area classification;
- relief-device sizing;
- separation-distance compliance;
- ASME mechanical design;
- SIL allocation;
- fire-protection design;
- authority-having-jurisdiction approval.

A real project would require a current jurisdiction-specific code basis, vendor documentation, mechanical/relief design, ventilation and detection design, electrical classification, materials review, fire protection, and multidisciplinary owner/AHJ review.

---

## 9. Discussion

### 9.1 What survived the publication audit

Three original claims survive with strengthened support:

1. **Material balance.** The 3,000 kg d⁻¹ production basis and electrolysis stoichiometry are dimensionally and chemically straightforward.
2. **Hydrogen compression as a screen.** The simplified equation agrees within 7.10% of an exact-basis real-fluid model and within 2.23% of DWSIM on a separate matched basis.
3. **Economic screening.** The lifecycle extension closes exactly to the original annualized case before new mechanisms are introduced and behaves monotonically under declared sensitivity tests.

### 9.2 What was downgraded

The audit removes two tempting but inadequately supported design interpretations:

- the 2.209 MW electrical-minus-LHV quantity is **not** treated as an electrolyzer cooling duty;
- the resulting 184.1 m² HX area and the 0.515 m separator diameter remain supplemental screening quantities.

This distinction is central to the paper's purpose: reproducibility alone does not make a quantity physically decision-grade.

### 9.3 Compression interpretation

The exact-basis CoolProp comparison indicates the simple constant-(k) model underestimates the selected real-fluid result by 7.10%. This is acceptable for the study's predeclared screening criterion but is material enough that detailed design or high-resolution economics should use real-fluid thermodynamics and eventually vendor/compressor-map data.

The study also does not claim the chosen 31→351 bar pressure route is optimal. Hancke et al. [5] show that electrolysis pressure and mechanical compression should be evaluated as a coupled system tradeoff.

### 9.4 Economic interpretation

The DOE 2026-target case at USD 0.03 kWh⁻¹ produces a modeled lifecycle LCOH of USD 2.038 kg⁻¹ after the screened replacement/degradation terms. This value should not be compared casually with published plant LCOH because the boundary and finance model are intentionally incomplete.

The useful result is the **controlled decomposition and sensitivity**, not the absolute number. In the declared design space, electricity price dominates cost variability. This agrees directionally with the review literature [8], but the numerical sensitivity coefficients are specific to this model.

### 9.5 Negative evidence

Two negative findings are retained:

- a DWSIM case can solve numerically while violating intended compression physics;
- an initial CoolProp phase-label test failed because the test assumption was wrong.

Both cases reinforce the same methodological point: verification must test engineering meaning, not only software execution.

---

## 10. Limitations and Threats to Validity

1. DOE guideposts are not vendor performance data.
2. The model has no dynamic stack dispatch, turndown, start/stop cycling, or renewable profile.
3. Degradation is represented as a simple voltage-rate energy penalty.
4. Replacement is lifetime-triggered rather than optimized.
5. The lifecycle finance is not a full H2A implementation.
6. Drying, storage, detailed water treatment, site infrastructure, and several BOP capital categories are excluded.
7. The compressor screen assumes equal stage ratios, ideal intercooling, and fixed isentropic efficiency.
8. CoolProp improves thermodynamic validation but does not provide a compressor map, driver efficiency, leak loss, mechanical limits, or vendor staging.
9. The DOE system-SEC delivery-pressure boundary is not inferred.
10. The heat-exchanger and separator calculations are supplemental only.
11. LHS percentiles are not probabilities.
12. Safety standards are contextual; no compliance review has been performed.
13. Validation is computational/literature/cross-model; there is no operating-plant validation.
14. Public authorship, repository, DOI, and archival release are not yet established.

---

## 11. Reproducibility and Release Integrity

### 11.1 Core environment

The core model uses Python standard library only.

Current validation:

- normal core/publication environment: **27/27 tests passed**;
- fresh standard-library venv: **27/27 tests passed**.

### 11.2 Independent property environment

The optional thermodynamic-validation environment is pinned to:

- CoolProp 8.0.0;
- NumPy 2.5.2.

Validation: **6/6 tests passed**.

CoolProp is not a hidden core dependency.

### 11.3 Release artifacts

Machine-readable results:

- `artifacts/publication_upgrade_summary.json`
- `artifacts/publication_doe_lifecycle_scenarios.csv`
- `artifacts/publication_oat_sensitivity.csv`
- `artifacts/publication_lhs_sensitivity.csv`
- `artifacts/coolprop_actual_basis_compressor_validation.json`
- `artifacts/publication_claim_ledger.csv`

Source/method files:

- `src/mini_feed.py`
- `src/publication_upgrade.py`
- `src/coolprop_compressor_validation.py`
- `docs/PUBLICATION_METHODS.md`
- `docs/LITERATURE_COMPARISON.md`
- `references/publication.bib`

The release-manifest builder computes SHA-256 hashes and scans selected release files for obvious private Windows paths, secret assignments, and private-key material. The current scan covers 29 candidate files with no missing files or findings.

A public repository/DOI has **not** been created; none is claimed.

---

## 12. Conclusions

A preliminary PEM hydrogen mini-FEED becomes more credible when it is treated as a set of testable claims rather than as a polished plant-design narrative.

For the nominal 3,000 kg d⁻¹ case, the original constant-(k) 31-to-351-bar compression screen is 1.3059 kWh kg⁻¹ H₂. Independent CoolProp thermodynamics predict 1.3986 kWh kg⁻¹ on the same basis, 7.10% higher, while a separate matched-basis DWSIM comparison differs by 2.23%. These checks support the simplified compressor equation as a screening tool but not as detailed compressor design.

The degradation/replacement lifecycle extension closes exactly to the original annualized LCOH before the new mechanisms are enabled. At the DOE 2026-target technology combination and a project electricity price of USD 0.03 kWh⁻¹, the screened replacement/degradation terms raise modeled LCOH from USD 1.9446 to 2.0383 kg⁻¹. Across both one-at-a-time and bounded global sensitivity analyses, electricity price is the dominant cost driver over the declared ranges.

Equally important, the publication audit rejects unsupported interpretations. Electrical input minus hydrogen LHV is not promoted as a validated cooling duty, and the associated heat-exchanger and separator sizes remain supplemental. The resulting contribution is therefore not a claim of a complete hydrogen plant design, but a reproducible engineering workflow for separating validated screening evidence from quantities that require detailed process, vendor, or code-level development.

---

## References

[1] U.S. Department of Energy. *Technical Targets for Proton Exchange Membrane Electrolysis*. Hydrogen and Fuel Cell Technologies Office. Accessed 2026-08-30.

[2] U.S. Department of Energy. *DOE H2A Production Analysis*. Hydrogen Program. Accessed 2026-08-30.

[3] International Organization for Standardization. *ISO 22734-1:2025: Hydrogen generators using water electrolysis — Part 1: Safety*. 2025.

[4] National Fire Protection Association. *NFPA 2: Hydrogen Technologies Code*. 2026 edition.

[5] Hancke, R., Holm, T., Ulleberg, Ø. The case for high-pressure PEM water electrolysis. *Energy Conversion and Management* 261 (2022) 115642. https://doi.org/10.1016/j.enconman.2022.115642.

[6] Campbell-Stanway, C., Becerra, V., Prabhu, S. Techno-economic analysis with electrolyser degradation modelling in green hydrogen production scenarios. *International Journal of Hydrogen Energy* 106 (2025) 80–95. https://doi.org/10.1016/j.ijhydene.2025.01.359.

[7] Arnold, M., Brandt, J., Tjarks, G., Vanselow, A., Hanke-Rauschenbach, R. Cost-optimized replacement strategies for water electrolysis systems affected by degradation. *Energy Conversion and Management: X* 28 (2025) 101261. https://doi.org/10.1016/j.ecmx.2025.101261.

[8] Aminaho, E.N., Aminaho, N.S., Aminaho, F. Techno-economic assessments of electrolyzers for hydrogen production. *Applied Energy* 399 (2025) 126515. https://doi.org/10.1016/j.apenergy.2025.126515.

[9] Bell, I.H., Wronski, J., Quoilin, S., Lemort, V. Pure and Pseudo-pure Fluid Thermophysical Property Evaluation and the Open-Source Thermophysical Property Library CoolProp. *Industrial & Engineering Chemistry Research* 53(6) (2014) 2498–2508. https://doi.org/10.1021/ie4033999.

---

## Internal release note

This version is the active publication candidate. Before public release, the final audit must still resolve:

1. authorship and affiliation;
2. project-authored code/text license;
3. public repository/archive location and citation metadata;
4. final manifest regeneration after all manuscript edits;
5. final claim-ledger/manuscript cross-check.
