# Literature Comparison Matrix

Accessed/verified: 2026-08-30.

This table is used to position the manuscript contribution. It is **not** a claim that the project reproduces the cited studies.

| Reference | Scope / method | Result relevant to this project | Relationship to this work |
|---|---|---|---|
| U.S. DOE, *Technical Targets for Proton Exchange Membrane Electrolysis* | PEM stack/system technology status and targets | System SEC 55 / 51 / 46 kWh kg-1 H2 and uninstalled system CAPEX 1000 / 250 / 150 USD kW-1 for 2022 status / 2026 target / ultimate; DOE states target combinations are guideposts and should be met simultaneously | Supplies technology-status/target scenarios only. This project does not claim those values are achieved by the hypothetical plant. |
| Hancke, R., Holm, T., Ulleberg, Ø. (2022), *Energy Conversion and Management* 261, 115642, DOI 10.1016/j.enconman.2022.115642 | TEA of high-pressure PEM electrolysis versus conventional PEM plus mechanical compression | Compares 30 bar PEM + compression with 80, 200, 350 and 700 bar PEM; identifies a system-level pressure/compression tradeoff | Establishes prior art. This work does not claim novelty in recognizing compression as a system tradeoff; it contributes a reproducible compressor V&V workflow inside a mini-FEED screen. |
| Campbell-Stanway, C., Becerra, V., Prabhu, S. (2025), *International Journal of Hydrogen Energy* 106, 80-95, DOI 10.1016/j.ijhydene.2025.01.359 | Electrolyser degradation modeling integrated with TEA | Reports degradation-related changes in yield and LCOH and explicitly tracks replacement effects | Establishes prior art for degradation-aware economics. This project's degradation treatment is deliberately simpler and used as a bounded screening extension. |
| Arnold, M., Brandt, J., Tjarks, G., Vanselow, A., Hanke-Rauschenbach, R. (2025), *Energy Conversion and Management: X* 28, 101261, DOI 10.1016/j.ecmx.2025.101261 | Optimization of stack replacement under degradation | Finds degradation scale can materially change cost-optimal replacement timing; public data/code are available on Zenodo | Shows that replacement timing is a research problem in its own right. This work does not optimize replacement; it uses explicit lifetime-triggered replacement to expose the lifecycle-cost boundary. |
| Aminaho, E.N., Aminaho, N.S., Aminaho, F. (2025), *Applied Energy* 399, 126515, DOI 10.1016/j.apenergy.2025.126515 | Review of TEA across AWE, PEM, SOEC and AEM | Reports electricity cost as more than 60% of LCOH across reviewed technologies and emphasizes deployment/site dependence | Used only to contextualize the project's sensitivity ranking. It does not validate the numerical LCOH values in this case study. |
| Bell, I.H., Wronski, J., Quoilin, S., Lemort, V. (2014), *Industrial & Engineering Chemistry Research* 53(6), 2498-2508, DOI 10.1021/ie4033999 | Open-source thermophysical property library CoolProp | Provides the property framework used for the independent real-fluid compressor calculation | Supplies the independent property model for the exact-basis 31 to 351 bar compressor cross-check. |
| DWSIM 10.2.3 sibling validation project | Independent Peng-Robinson process simulation plus NIST-Shomate screen and physical gates | On a matched 20 to 200 bar basis, DWSIM duty differs from the mini-FEED equation by 2.23%; a solver-success/physics-failure negative case is preserved | Cross-model engineering V&V. It is local project evidence, not external peer review. |

## Positioning conclusion

The literature already covers PEM techno-economics, degradation, replacement optimization, and pressure/compression tradeoffs. The manuscript therefore **must not** claim novelty in any of those individual concepts.

The credible contribution is narrower:

> a reproducible screening mini-FEED case study that combines explicit source/assumption separation, cross-model compressor verification, a negative physical-validity control, degradation/replacement-aware lifecycle screening, and bounded sensitivity analysis with claim-level traceability.

This positioning supports an engineering methods / reproducibility / case-study preprint. It does not support a claim of new PEM electrochemistry or a bankable plant-design methodology.
