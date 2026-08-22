# OCV Decay as a Crossover-Related Diagnostic

## Source-derived motivation
The associated Brundiers et al. publication analyzes recurring 300 s open-circuit-voltage (OCV) decay periods. The authors report:
- each OCV phase lasts approximately 300 s;
- beginning-of-test curves show a slow decay followed by a rapid voltage drop, with the abrupt drop initially around 100-130 s;
- with aging, the reference sample shifts toward slower OCV decay;
- all GRC-containing samples shift toward faster OCV equalization;
- the temporal evolution occurs primarily in the first approximately 250 h, similar to the hydrogen-in-oxygen run-in behavior;
- the publication interprets the relationship as potentially useful for diagnostics but does **not** establish direct causality.

## Local extraction method
A targeted streaming pass retained only OCV rows from the four raw CSVs.

Recovered:
- Reference: 479,423 OCV rows, 133 cycles
- PtNano: 508,855 rows, 138 cycles
- PtBlack: 543,239 rows, 138 cycles
- Pt/C: 517,904 rows, 133 cycles

These cycle counts exactly match the protocol-counter counts found in the full dataset profile.

For each OCV cycle, the project calculates:
- initial median voltage;
- voltage near 60, 100, 120 and 150 s;
- time to first cross 1.0 V;
- time to first cross 0.5 V;
- final median voltage.

The threshold-crossing metrics are **project-defined diagnostics**, not metrics defined by the source paper.

## Beginning-to-end time-to-1.0-V result

| Experiment | First cycle, s | Last cycle, s | Change, s |
|---|---:|---:|---:|
| Reference | 64.3 | 172.2 | +107.9 |
| PtNano | 61.5 | 60.6 | -0.9 |
| PtBlack | 72.4 | 23.5 | -48.9 |
| Pt/C | 63.8 | 25.1 | -38.7 |

The sign pattern agrees with the publication's qualitative observation: the reference becomes slower while GRC samples generally shift faster. PtNano shows a much smaller threshold-time shift than PtBlack/PtC under this particular metric.

## Matched-cycle relationship with H2-in-O2
OCV cycle metrics were joined to the 0.25 A/cm2 constant-current corrected H2-in-O2 median using the same experiment and protocol counter.

Spearman correlation between H2-in-O2 and **time to 1.0 V**:
- PtBlack: rho = -0.9708, n=138
- Pt/C: rho = -0.6023, n=133
- PtNano: rho = -0.2544, n=137
- Reference: rho = +0.2543, n=133

Spearman correlation between H2-in-O2 and **voltage at 120 s**:
- PtBlack: rho = -0.9870
- Pt/C: rho = -0.9204
- PtNano: rho = -0.6599
- Reference: rho = +0.2496

## Interpretation
For GRC-containing samples, increasing measured H2-in-O2 tends to coincide with faster/lower OCV decay metrics, most strongly for PtBlack and Pt/C. The reference has the opposite sign under the project-defined time-to-threshold metric.

This independently supports the source paper's claim that OCV evolution may provide a useful non-invasive indicator associated with crossover/material changes.

It does **not** establish that crossover causes the OCV evolution. Both signals can respond to common underlying membrane/electrode/GRC changes, and the paper explicitly leaves the mechanism unresolved.

## Limitations
- Fixed 1.0 V and 0.5 V thresholds are project-defined.
- Cycle number is used as the matching key between OCV and constant-current H2 measurements; exact temporal separation within the stress sequence remains.
- Spearman correlation measures monotonic association only.
- Repeated measurements are time-correlated, so p-values should not be interpreted as independent-sample causal evidence.
- A mechanistic diagnostic model would need independent validation on different cells/tests.
