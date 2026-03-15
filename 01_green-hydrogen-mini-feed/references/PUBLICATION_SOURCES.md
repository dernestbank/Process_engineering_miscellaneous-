# Publication Upgrade Sources

Access date for web-verified sources: 2026-08-30.

| Source | Type / status | Exact use in upgrade |
|---|---|---|
| U.S. DOE, Technical Targets for Proton Exchange Membrane Electrolysis | U.S. government technical targets | DOE 2022 status / 2026 target / ultimate values for system SEC, system CAPEX, stack CAPEX, degradation and lifetime. DOE explicitly notes target combinations are guideposts and should be achieved simultaneously. |
| DOE Hydrogen Program, H2A Production Analysis and H2A Analysis | U.S. government methodology | Methodological benchmark for transparent assumptions, consistent hydrogen-cost analysis and discounted-cash-flow framing. Project does not claim to implement the full H2A tax/finance model. |
| ISO 22734-1:2025, Hydrogen generators using water electrolysis — Part 1: Safety | Current international standard, published July 2025 | Current electrolyzer-generator safety-standard context. ISO lists ISO 22734:2019 as withdrawn/superseded. Full normative compliance is not claimed because the standard text/code review is outside this portfolio scope. |
| Hancke, Holm & Ulleberg (2022), *The case for high-pressure PEM water electrolysis*, Energy Conversion and Management 261, 115642, DOI 10.1016/j.enconman.2022.115642 | Peer-reviewed, open access | Prior art for pressure/compression tradeoff; compares conventional ~30 bar PEM + mechanical compression with 80/200/350/700 bar PEM operation. |
| *Techno-economic analysis with electrolyser degradation modelling in green hydrogen production scenarios* (2025), International Journal of Hydrogen Energy 106, 80–95, DOI 10.1016/j.ijhydene.2025.01.359 | Peer-reviewed, open access | Prior art showing stack degradation/replacement can materially affect yield and LCOH; used to justify explicit degradation/lifetime treatment. |
| Arnold et al. (2025), *Cost-optimized replacement strategies for water electrolysis systems affected by degradation*, Energy Conversion and Management: X 28, 101261, DOI 10.1016/j.ecmx.2025.101261 | Peer-reviewed, CC BY 4.0; public model/data on Zenodo | Prior art for replacement timing and degradation sensitivity; supports treating stack life/replacement as an explicit lifecycle variable rather than a footnote. |
| Aminaho et al. (2025), *Techno-economic assessments of electrolyzers for hydrogen production*, Applied Energy 399, 126515, DOI 10.1016/j.apenergy.2025.126515 | Peer-reviewed, open access review | Broad TEA context; literature review reports electricity cost as dominant LCOH contributor across electrolyzer technologies. |
| DWSIM 10.2.3 official MCP validation project in sibling workspace | Locally verified independent process-simulation evidence | Cross-validation of the compressor equation on an identical 3,000 kg/day, 20→200 bar, 308.15 K, 75% efficiency, one-stage basis using Peng–Robinson DWSIM. |
| NIST Chemistry WebBook H2 Shomate heat-capacity data, as preserved in DWSIM-MCP validation | Authoritative thermophysical reference used by independent screen | Independent H2 ideal-gas/Shomate duty reconciliation behind the DWSIM validation artifact. |

## Source boundaries

### DOE targets are not measured project data
DOE's PEM target page reports:
- 2022 system energy efficiency status: 55 kWh/kg H2;
- 2026 system target: 51 kWh/kg H2;
- ultimate system target: 46 kWh/kg H2;
- 2022 system uninstalled CAPEX status: USD 1,000/kW;
- 2026 system target: USD 250/kW;
- ultimate system target: USD 150/kW;
- stack CAPEX: 450 / 100 / 50 USD/kW for 2022 status / 2026 target / ultimate;
- degradation: 4.8 / 2.3 / 2.0 mV/kh;
- stack lifetime: 40,000 / 80,000 / 80,000 h.

The publication-upgrade model uses those combinations as public technology-status/target scenarios. They are not vendor quotations or achieved plant values.

### Project-authored scenario ranges
These are exploratory ranges, not probability distributions:
- electricity price: USD 0.02–0.08/kWh;
- availability: 0.60–0.95;
- installation factor: 1.50–2.00.

The 2,000-point Latin-hypercube study is therefore a bounded design-space exploration. Percentiles summarize sampled scenario space and must **not** be described as real-world confidence intervals or probability-of-cost outcomes.

### Safety standard
ISO 22734-1:2025 is cited as current context. The project does not reproduce paywalled normative requirements and does not claim ISO certification/compliance.


| CoolProp 8.0.0 official documentation, https://coolprop.org/ | Open-source thermophysical-property library documentation | Independent real-fluid hydrogen compressor validation on the exact 31→351 bar three-stage design basis. Local validation environment records CoolProp 8.0.0 / gitrevision ae81610e7d23efc57f9d051c8e70a4d66e87537f. |
| Bell, Wronski, Quoilin & Lemort (2014), *Pure and Pseudo-pure Fluid Thermophysical Property Evaluation and the Open-Source Thermophysical Property Library CoolProp*, Ind. Eng. Chem. Res. 53(6):2498–2508, DOI 10.1021/ie4033999 | Peer-reviewed CoolProp method/citation | Required academic citation for the CoolProp property-validation layer. |
| NFPA 2:2026, *Hydrogen Technologies Code* | Current U.S. hydrogen code context | Current fire/life-safety context; NFPA LiNK lists Chapter 13 for Hydrogen Generation Systems. No compliance claim. |

## CoolProp validation boundary
CoolProp 8.0.0 is installed only in the optional `.pub_validation` environment. The core mini-FEED implementation remains standard-library-only. The real-fluid validation uses hydrogen enthalpy/entropy properties to calculate three equal-ratio compression stages with ideal intercooling back to 313.15 K and 75% isentropic efficiency.

The validation checks the **actual original compressor basis**:
- 31 bar(abs) → 351 bar(abs);
- 3 stages;
- 313.15 K interstage inlet temperature;
- 75% isentropic efficiency.

CoolProp returns supercritical phase labels because all modeled hydrogen states are far above the 33.14 K critical temperature. The physical validation therefore checks single-phase supercritical/gas-like states rather than requiring the literal software phase label `gas`.
