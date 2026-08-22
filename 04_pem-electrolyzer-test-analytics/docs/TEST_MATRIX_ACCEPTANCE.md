# Test Matrix and Acceptance Criteria

## Purpose
Define a promotion gate for the public-data PEM electrolyzer analysis. Passing these checks means the **analysis pipeline is reproducible and internally validated**. It does not certify a commercial stack or validate DOE target compliance.

| Gate | Acceptance criterion | Rationale |
|---|---|---|
| Source integrity | ZIP size and MD5 exactly match Zenodo | Prevent analysis of partial/altered raw data |
| Schema | Exact source columns present; malformed input rejected | Prevent silent column mismatch |
| Protocol coverage | 16 POL_GEIS + 8 H2_char + 138 stress cycles per experiment | Reconcile source notebook/protocol |
| Current density | 12 A -> 3.0 A/cm2; 1 A -> 0.25 A/cm2 at 4 cm2 | Dimensional check |
| Polarization extraction | 16 curves x 17 points x 4 experiments = 1,088 points | Reproduce author extraction structure |
| H2 characterization | 4 x 8 x 7 = 224 current/counter cells | Ensure like-for-like crossover comparisons |
| Data-quality handling | Impossible pressure artifacts explicitly surfaced, not silently clipped | Preserve negative/dirty-data evidence |
| Split integrity | Last 4 complete characterization cycles held out; no cycle overlap | Avoid random-row/time leakage |
| Model accuracy | Per-experiment held-out MAE <20 mV, RMSE <30 mV, R2 >0.98 | Transparent practical predictive gate for this dataset |
| Model uncertainty | 97.5th percentile bootstrap held-out MAE <40 mV | Check sensitivity to training-cycle resampling |
| Publication reconciliation | Preserve PtNano discrepancy; do not tune to publication | Protect methodological independence |
| OCV diagnostic | Reference slower while PtBlack/PtC faster under fixed threshold metric | Qualitative external reconciliation |
| Energy proxy | Faradaic voltage-to-electricity conversion dimensionally reconciles | Bounded stack/system implication |

## Model input window
The semi-empirical polarization model uses only:
- 0.05 <= current density <= 3.05 A/cm2;
- 1.30 <= cell voltage <= 2.50 V.

The lower-current limit avoids the near-OCV/transition region where isolated PtBlack/PtC values are not representative of a stable electrolysis polarization point. The voltage bounds are engineering QA bounds established before model fitting; they are not residual-based outlier removal.

## Model form
For each experiment separately:

V = b0 + b1 ln(j) + b2 j + b3 t + b4 j t

where:
- V = measured cell voltage;
- j = current density, A/cm2;
- t = elapsed test time in 1000 h.

This is a transparent semi-empirical regression. Coefficients are descriptive and should not be interpreted as independently identified electrochemical kinetic/ohmic parameters.

## Holdout design
- Training: characterization counters 1-12.
- Test: counters 13-16.
- Entire cycles are held out.
- No random-row split.

## Failure policy
Any failed acceptance check leaves EVIDENCE.md NOT RESUME-READY. A test may be revised only when there is an engineering/documentation reason; thresholds are not loosened merely to make a run pass.
