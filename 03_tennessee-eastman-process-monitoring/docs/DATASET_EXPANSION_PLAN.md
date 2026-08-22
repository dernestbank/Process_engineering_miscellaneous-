# Dataset Expansion and Statistical Validation Plan

## Current dataset
The implemented PCA baseline currently uses the classic Braatz-style files:
- one normal training realization;
- one normal test realization;
- selected single test realizations for faults 1, 4, and 6.

This is appropriate for a reproducible baseline and mechanism/RCA demonstration, but it is not enough to estimate robust fault-detection distributions across random process-noise realizations.

## Stronger public benchmark: Rieth et al.
The public Rieth benchmark was designed to address this limitation. Its documented structure includes:
- 500 independent simulations per fault;
- non-overlapping random-number seeds;
- 500-sample training runs and 960-sample test runs;
- 3-minute sampling;
- fault injection at 1 hour in test data;
- the same 41 XMEAS + 11 XMV process-variable structure;
- CC0 / public-domain dataset status through Harvard Dataverse.

## Why this matters for this portfolio
A detector can look excellent or poor on a single fault realization because of stochastic process variation. Repeated independent simulations allow:
- distribution of post-fault detection rates;
- distribution of detection delay;
- confidence intervals for false-alarm rate;
- per-fault robustness assessment;
- comparison of PCA against a second baseline such as EWMA/CUSUM without relying on one lucky simulation.

## Recommended staged validation
### Stage A — current selected faults
Use Rieth repeated runs for faults 1, 4 and 6 first:
- 20-50 independent runs per fault for a lean validation;
- keep the current PCA model architecture fixed;
- report median and 5th/95th percentile detection delay;
- report mean/CI false-alarm and detection rates;
- test whether the RCA top-variable pattern is stable across runs.

### Stage B — broader fault coverage
Expand to the step faults 1-7, then random/sticking/drift cases. This is more informative than jumping immediately to all 20 faults because different disturbance classes stress different detectors.

### Stage C — method comparison
Compare:
- PCA T2/SPE baseline;
- EWMA or CUSUM univariate/multivariate screening;
- optional modern classifier only after the unsupervised baseline is fully characterized.

## Evidence boundary
Do not merge metrics from the classic single-run Braatz data and Rieth repeated-run data into one headline number. Report them as separate validation layers because the simulation ensembles and sampling structures differ.

## Source
Rieth et al., Issues and Advances in Anomaly Detection Evaluation for Joint Human-Automated Systems, AHFE 2017 / Springer 2018, DOI 10.1007/978-3-319-60384-1_6. Public dataset: Harvard Dataverse DOI 10.7910/DVN/6C3JR1.
