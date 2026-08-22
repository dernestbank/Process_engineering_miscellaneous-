# Publication Reconciliation and Method Notes

## Purpose
Use published results as an external validation target for the local extraction pipeline while keeping publication-derived values separate from locally calculated values.

## Source-derived publication findings
Brundiers et al. report:
- approximately 1,500 h of testing at 30 bar absolute cathode pressure;
- a pronounced run-in period during roughly the first 250 h;
- most change in measurable hydrogen-in-oxygen for GRC samples occurs during that run-in;
- later phase-(ii) apparent increases of approximately:
  - PtNano: **0.035 vol.% per 1,000 h**
  - PtBlack: **0.071 vol.% per 1,000 h**
  - Pt/C: **0.073 vol.% per 1,000 h**
- the time-resolved result in their Fig. 9 uses the **0.25 A/cm2 constant-current phase of the stress protocol**;
- the paper explicitly warns that linear extrapolation is illustrative, not predictive.

The paper also reports that electrochemical polarization performance generally converges after conditioning; at high current density, cell voltage decreases for all samples except Pt/C, which shows a slight increase at 3 A/cm2.

## Local extraction: polarization
The author-provided notebook method was reproduced:
1. isolate one POL_GEIS counter;
2. separate CC rows from GEIS rows;
3. split GEIS blocks using time gaps;
4. average the 20 CC rows immediately preceding each GEIS block;
5. keep the first 17 current steps;
6. convert current to current density with the 4 cm2 active area.

Locally recovered:
- 16 curves per experiment;
- 17 points per curve;
- 1,088 polarization points total;
- high-current step approximately 3.0 A/cm2.

Beginning-to-end 3 A/cm2 change from the locally extracted polarization curves:
- Reference: -5.64 mV;
- PtNano: -206.86 mV;
- PtBlack: -86.24 mV;
- Pt/C: +50.06 mV.

The **direction** for Pt/C versus the other samples agrees with the publication's qualitative high-current observation. The large magnitude changes for PtNano/PtBlack include conditioning/run-in effects and should not be reported as simple degradation rates.

## Local extraction: H2-in-O2 during H2_char
The characterization data resolve seven repeated current-density targets:
0.10, 0.25, 0.50, 0.75, 1.0, 2.0 and 3.0 A/cm2.

All expected 4 x 8 x 7 = **224 experiment/counter/current characterization cells** are present after aggregation.

At 0.25 A/cm2, first-to-last median corrected H2-in-O2 from H2_char is:
- Reference: 9.528 -> 7.629 vol.%
- PtNano: 1.142 -> 1.516 vol.%
- PtBlack: 0.298 -> 0.413 vol.%
- Pt/C: 0.073 -> 0.178 vol.%

These are characterization-block comparisons, not the paper's phase-(ii) regression data.

## Local extraction: phase-(ii) 0.25 A/cm2 constant-current data
A targeted second scan retained corrected GC readings specifically during CstC_1A, matching the paper's stated data source.

Retained corrected GC rows across CstC_1A/CstC_12A:
- Reference: 24,102
- PtNano: 24,445
- PtBlack: 24,397
- Pt/C: 24,128

Using one median H2 value per CstC_1A cycle and a linear fit for cycles at >=250 h:

| Experiment | Local slope, vol.%/1000 h | Published approximate slope | Relative difference |
|---|---:|---:|---:|
| PtBlack | 0.07521 | 0.071 | 5.9% |
| Pt/C | 0.07458 | 0.073 | 2.2% |
| PtNano | 0.06118 | 0.035 | 74.8% |

## Interpretation of the mismatch
PtBlack and Pt/C reproduce the published approximate rates closely enough to support the extraction methodology.

PtNano does **not** reconcile closely. Possible reasons to investigate include:
- exact phase-(ii) start/selection convention used for the paper's regression;
- whether the publication regressed a further processed/smoothed time series;
- any exclusions documented in the SI;
- differences between mean/median/cycle selection;
- known data-quality interruptions.

No method will be chosen solely because it reproduces the published PtNano rate. The discrepancy is retained as a validation question.

## Important modeling conclusion
The 3 A/cm2 polarization-voltage trends must not be directly compared with DOE's stack degradation-rate target as though they are the same test metric. This dataset includes repeated conditioning/stress protocols, GRC-specific evolution, and a small research cell. DOE values remain external technology targets rather than an acceptance threshold for these measurements.
