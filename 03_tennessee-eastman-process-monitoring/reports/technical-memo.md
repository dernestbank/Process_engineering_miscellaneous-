# Technical Memo — Tennessee Eastman Process Monitoring, Fault Detection & RCA

## Problem
Build an interpretable process-monitoring baseline that distinguishes normal operation from selected Tennessee Eastman benchmark faults and converts multivariate residuals into useful operator-facing RCA screening.

## Scope and data
The validated scope is deliberately frozen to normal operation plus Faults 1, 4 and 6. Public Braatz-style files provide 500 normal training samples, one 960-sample normal test, and 960-sample fault runs with 52 variables: 41 XMEAS measurements followed by 11 XMV manipulated variables. The public reference documentation uses a 3-minute sampling interval; test faults are treated as beginning at sample 160 in this project.

This is not a complete 21-fault benchmark and is not presented as commercial plant experience.

## Method
Normal training data are standardized, then PCA retains enough components to cover at least 90% of cumulative standardized variance. Hotelling T2 measures score-space deviation and SPE/Q measures residual-space deviation. A first design using training-only empirical 99th-percentile thresholds produced roughly a 30% alarm rate on an independent normal sequence; that failed design was preserved and rejected. Final thresholds are calibrated on the first 480 samples of an independent normal test without using fault labels.

For diagnostics, the project averages post-onset squared residual contributions and ranks the highest-contributing variables. Feature IDs are then mapped to the published XMEAS/XMV names. This is an RCA screening method, not causal proof.

## Validated results
A clean rerun on 2026-08-29 reproduced 31 principal components explaining 90.2319% of normal standardized variance. Calibrated limits are T2 = 59.17395 and SPE = 17.51855.

Post-fault combined alarm rates are:
- Fault 1: 99.75%, first alarm 2 samples after onset = 6 minutes.
- Fault 4: 99.75%, alarm at onset.
- Fault 6: 100.00%, alarm at onset.

The held-out normal segment, samples 160-959, has a 3.875% combined alarm rate. Therefore the per-statistic empirical 99% limits must not be described as a 1% combined false-alarm rate.

## RCA examples
### Fault 4 — reactor cooling-water inlet-temperature step
The strongest SPE contributors are XMV(10), reactor cooling-water flow, and XMEAS(9), reactor temperature. This is the clearest mechanism alignment in the benchmark and supports a troubleshooting sequence that checks cooling-water temperature/flow/controller action before following downstream composition consequences.

### Fault 1 — A/C feed-ratio disturbance
The top contributions include purge-gas components A, C and B, reactor cooling-water outlet temperature, and compressor work. The composition dominance is consistent with a feed-ratio upset affecting reactor/recycle conditions, but the contribution ranking alone cannot identify the imposed A/C ratio without the benchmark label.

### Fault 6 — loss of A feed
Reactor temperature, compressor work, reactor cooling-water flow and compressor recycle valve are among the largest residual contributors. The direct A-feed measurement is not in the top five, which is intentionally documented because residual contribution analysis highlights multivariate inconsistency rather than necessarily the physically disturbed signal.

## Validation
`python tests/validate.py` passes six checks covering data dimensions, finite statistics, malformed 51-feature input rejection, held-out normal alarm sanity and strong post-fault detection for Faults 1, 4 and 6. A clean execution of `python src/analyze_tep.py` reproduces the stored JSON/CSV metrics and the Fault-4 monitoring figure.

## Recommendation
Use the workflow as a transparent first-line multivariate process-monitoring and triage screen. For a production deployment, recalibrate limits on representative plant operating regimes, quantify alarm performance across operating modes, and combine contribution analysis with process topology/control-logic knowledge rather than treating rankings as causal diagnosis.

## Evidence boundary
The project proves reproducible benchmark analytics, fault-detection metrics and process-variable interpretation on public data. It does not claim a full 21-fault benchmark, proprietary plant deployment, or causal fault localization from PCA alone.
