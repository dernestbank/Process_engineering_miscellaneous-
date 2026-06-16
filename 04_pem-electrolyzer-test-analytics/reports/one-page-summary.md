# One-Page Evidence Summary

## PEM Electrolyzer Test & Stack Performance Analytics

**Public-data engineering validation project | 2026**

### What was analyzed
Four approximately 1,500 h PEM water-electrolysis single-cell experiments from a CC BY 4.0 public dataset:
Reference, PtNano, PtBlack and Pt/C.

### Reproducibility
- Exact Zenodo archive size + MD5 verified.
- ~23.76 million source rows profiled.
- 64 repeated polarization curves reconstructed.
- 224 H2 characterization current/cycle cells recovered.
- 13/13 validation tests passed.

### Held-out voltage model
Whole polarization cycles 13-16 held out.

| Experiment | Test MAE | Test RMSE | R2 |
|---|---:|---:|---:|
| Reference | 11.95 mV | 16.60 mV | 0.9910 |
| PtNano | 18.04 mV | 20.78 mV | 0.9865 |
| PtBlack | 15.54 mV | 21.15 mV | 0.9871 |
| Pt/C | 12.93 mV | 25.18 mV | 0.9844 |

### Engineering findings
- Measured 3 A/cm2 beginning-to-end voltage change: Reference -5.6 mV, PtNano -206.9 mV, PtBlack -86.2 mV, Pt/C +50.1 mV.
- 0.25 A/cm2 late crossover slopes reproduce the publication closely for PtBlack and Pt/C; PtNano mismatch is retained.
- OCV time-to-1 V moves Reference 64.3 -> 172.2 s while PtBlack moves 72.4 -> 23.5 s and Pt/C 63.8 -> 25.1 s.
- 10 mV cell-voltage change corresponds to approximately 0.2659 kWh/kg H2 in an ideal Faradaic cell-only electricity proxy.

### Dirty-data finding
Impossible raw pressure spikes were explicitly detected and preserved:
- PtBlack max 2,433 bar;
- PtNano max 298,307 bar.
No silent clipping or blanket imputation.

### Boundary
Public single-cell research-data analysis. Not proprietary stack testing, commercial qualification, causal OCV diagnosis or DOE target certification.
