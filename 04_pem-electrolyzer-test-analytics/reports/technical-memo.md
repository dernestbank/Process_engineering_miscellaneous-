# Technical Memo: Public PEM Electrolyzer Test and Performance Analytics

**Date:** 2026-08-29  
**Evidence status:** VALIDATED / RESUME-READY  
**Boundary:** Public single-cell research-data analysis, not proprietary stack-test ownership.

## Executive summary
A reproducible Python workflow was built around a recent public PEM water-electrolysis degradation dataset covering four approximately 1,500 h single-cell experiments. The raw archive was verified exactly against the published Zenodo size and MD5, then processed with phase-aware streaming logic into compact polarization, crossover, constant-current, EIS and OCV datasets.

The workflow independently reproduced the source notebook's experiment sizes and protocol counts, reconstructed all 64 repeated polarization curves, quantified source/data-acquisition problems rather than hiding them, and fitted a transparent semi-empirical voltage model using complete-cycle time holdouts. On the final four held-out polarization cycles, per-experiment MAE was 11.95-18.04 mV, RMSE 16.60-25.18 mV and R2 0.9844-0.9910.

The analysis also reproduced the qualitative aging direction reported in the associated paper for high-current polarization and OCV decay. A project-defined OCV threshold metric showed the Reference sample slowing from 64.3 to 172.2 s to cross 1.0 V, while PtBlack shortened from 72.4 to 23.5 s and Pt/C from 63.8 to 25.1 s. These diagnostics are associated with measured H2-in-O2 evolution but are not treated as causal proof.

## 1. Data and provenance
Primary dataset:
Brundiers et al., Zenodo 10.5281/zenodo.19361280, CC BY 4.0.

Archive verification:
- published/local size: 199,357,168 bytes;
- published/local MD5: b161b3a2eb0d655266bd13618da386a7;
- extracted source contents: four CSVs, author notebook and dataset documentation.

Independent local row-count verification:
- Reference: 5,904,798 rows, 1,514.76 h;
- PtNano: 5,948,728 rows, 1,515.01 h;
- PtBlack: 6,003,898 rows, 1,521.06 h;
- Pt/C: 5,906,897 rows, 1,505.09 h.

Each experiment contains:
- 16 POL_GEIS characterizations;
- 8 H2_char characterizations;
- 138 CstC_12A stress holds;
- 138 CstC_1A stress holds;
- 138 GEIS_12A and 138 GEIS_1A blocks.

## 2. Data quality
EIS and GC missingness is protocol-driven and was not imputed.

Pressure/conductivity missingness is approximately 14.8% for PtNano/PtBlack versus approximately 0.9% for Reference/Pt/C, consistent with source-documented connection problems.

The pipeline also surfaced impossible raw pressure values:
- PtBlack: 3,573 rows outside 20-50 bar between approximately 294 and 530 h, including a maximum of 2,433 bar;
- PtNano: 32 rows between approximately 511 and 524 h, including a maximum of 298,307 bar.

These values are preserved as raw evidence and excluded from physical interpretation.

## 3. Polarization reconstruction
The author-notebook extraction logic was reproduced exactly enough to recover:
- 16 curves per experiment;
- 17 current steps per curve;
- 1,088 total polarization points;
- highest current density approximately 3.0 A/cm2.

Beginning-to-end measured voltage change at approximately 3 A/cm2:
- Reference: -5.64 mV;
- PtNano: -206.86 mV;
- PtBlack: -86.24 mV;
- Pt/C: +50.06 mV.

The direction agrees with the associated publication's qualitative observation that high-current voltage decreased for the Reference/PtNano/PtBlack cases while Pt/C showed a slight increase. The large PtNano/PtBlack beginning-to-end changes include run-in/conditioning and are not labeled long-term degradation rates.

## 4. Held-out polarization model
Model form, fit separately to each experiment:

V = b0 + b1 ln(j) + b2 j + b3 t + b4 j t

Training uses complete characterization cycles 1-12. Cycles 13-16 are never used in fitting.

Held-out results:

| Experiment | MAE, mV | RMSE, mV | R2 | Bootstrap 97.5% MAE, mV |
|---|---:|---:|---:|---:|
| Reference | 11.95 | 16.60 | 0.9910 | 20.36 |
| PtNano | 18.04 | 20.78 | 0.9865 | 37.54 |
| PtBlack | 15.54 | 21.15 | 0.9871 | 31.73 |
| Pt/C | 12.93 | 25.18 | 0.9844 | 26.02 |

All predefined model gates passed.

## 5. H2 crossover analysis
The H2 characterization sequence resolves seven current-density levels:
0.10, 0.25, 0.50, 0.75, 1.0, 2.0 and 3.0 A/cm2.

All 4 x 8 x 7 = 224 expected experiment/counter/current cells were recovered.

For the stress protocol's 0.25 A/cm2 constant-current phase, a cycle-median regression after 250 h gives:
- PtBlack: 0.07521 vol.%/1000 h versus approximately 0.071 published;
- Pt/C: 0.07458 versus approximately 0.073 published;
- PtNano: 0.06118 versus approximately 0.035 published.

The PtNano mismatch is preserved. The method was not retuned merely to reproduce the publication.

## 6. OCV diagnostic
A transparent project-defined metric was calculated for each repeated OCV phase: time from phase start until voltage first falls below 1.0 V.

Beginning -> end:
- Reference: 64.3 -> 172.2 s;
- PtNano: 61.5 -> 60.6 s;
- PtBlack: 72.4 -> 23.5 s;
- Pt/C: 63.8 -> 25.1 s.

Matched-cycle Spearman association between corrected H2-in-O2 and time-to-1.0-V:
- PtBlack: -0.9708;
- Pt/C: -0.6023;
- PtNano: -0.2544;
- Reference: +0.2543.

This is consistent with the paper's qualitative OCV/crossover relationship, particularly for PtBlack and Pt/C. It is not causal evidence.

## 7. Cell-to-stack implication
The ideal Faradaic DC cell-electricity conversion is 26.590354 kWh/kg H2 per volt. Therefore:
- 10 mV cell-voltage change corresponds to approximately 0.2659 kWh/kg H2 in this ideal cell-only proxy.

At the first and final approximately 3 A/cm2 polarization points:

| Experiment | First proxy | Last proxy | Change, kWh/kg H2 |
|---|---:|---:|---:|
| Reference | 54.47 | 54.32 | -0.15 |
| PtNano | 60.32 | 54.82 | -5.50 |
| PtBlack | 57.59 | 55.30 | -2.29 |
| Pt/C | 55.91 | 57.24 | +1.33 |

These are **not** measured system-specific-energy values. They assume ideal Faradaic conversion and exclude balance-of-plant and electrical losses.

## 8. Validation
`python -m pytest tests/test_pem_analysis.py -q`:
- **13/13 tests passed**.

The tests cover provenance, dimensional conversion, protocol completeness, malformed input, cycle leakage, model accuracy/uncertainty, dirty-pressure surfacing, publication discrepancy preservation, OCV directional reconciliation and energy conversion.

## 9. Limitations
- Single-cell research data, not commercial-stack qualification.
- One experimental campaign and four material configurations.
- No independent temperature/pressure sensitivity can be claimed.
- Pressure/conductivity channels contain documented acquisition problems.
- Semi-empirical model coefficients are descriptive, not identified electrochemical parameters.
- OCV/H2 associations are time-correlated and non-causal.
- PtNano phase-II crossover-rate reconciliation remains unresolved.
- DOE targets are context only; no commercial target compliance claim is made.

## 10. Evidence artifacts
Core files:
- `figures/polarization_begin_end.svg`
- `figures/performance_model_heldout.svg`
- `figures/h2_crossover_025Acm2.svg`
- `figures/ocv_time_to_1V.svg`
- `artifacts/performance_model_metrics.csv`
- `artifacts/cell_energy_proxy_summary.csv`
- `artifacts/h2_phase2_method_sensitivity.csv`
- `artifacts/ocv_h2_spearman.csv`
- `docs/INITIAL_DATA_QA_FINDINGS.md`
- `docs/PUBLICATION_RECONCILIATION.md`
- `docs/TEST_MATRIX_ACCEPTANCE.md`
