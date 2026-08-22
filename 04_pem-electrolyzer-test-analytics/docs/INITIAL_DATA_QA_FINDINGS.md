# Initial Data QA Findings

## Evidence classes
This note separates:
- **Source-derived** information from the Zenodo metadata, author notebook and associated publication.
- **Locally verified** properties calculated directly from the downloaded CSV files.
- **Interpretation** that requires additional modeling and is not yet promoted as a result.

## Archive and schema

### Source-derived
The Zenodo record publishes:
- archive size: 199,357,168 bytes;
- MD5: b161b3a2eb0d655266bd13618da386a7;
- license: CC BY 4.0;
- four experiment files: Reference, PtNano, PtBlack and Pt/C.

### Locally verified
- Local archive size exactly matches 199,357,168 bytes.
- Local MD5 exactly matches the published hash.
- All four CSV files have the same 13-column raw schema.
- No rows are missing elapsed time, current, voltage, measurement_type or measurement_type_counter.

## Independent dataset-size verification
The streaming profiler reproduced the row counts embedded in the authors' example notebook:

| Experiment | Local rows | Duration, h | POL_GEIS counters | H2_char counters | CstC_12A | CstC_1A |
|---|---:|---:|---:|---:|---:|---:|
| Reference | 5,904,798 | 1514.758 | 16 | 8 | 138 | 138 |
| PtNano | 5,948,728 | 1515.012 | 16 | 8 | 138 | 138 |
| PtBlack | 6,003,898 | 1521.056 | 16 | 8 | 138 | 138 |
| Pt/C | 5,906,897 | 1505.087 | 16 | 8 | 138 | 138 |

This closes the first provenance/integrity gate.

## Protocol-driven missingness
EIS and GC variables are sparse by design:
- EIS frequency/magnitude/phase are missing in roughly 99.5-99.6% of all rows because EIS is only recorded in GEIS phases.
- Corrected/uncorrected H2-in-O2 is missing in roughly 99.5% of all rows because GC samples occur at a much slower rate.
- These fields must **not** be blanket-imputed.

Pressure/conductivity missingness differs materially:
- Reference: ~0.86% missing.
- Pt/C: ~0.87% missing.
- PtNano: ~14.82% missing.
- PtBlack: ~14.75% missing.

This is consistent with the source documentation's warning that PtNano/PtBlack experienced a temporary pressure/conductivity connection problem during the experiment.

## Locally observed pressure corruption
A targeted outlier scan identified values outside 20-50 bar only in PtNano/PtBlack:

| Experiment | Outlier rows | First h | Last h | Raw min bar | Raw max bar |
|---|---:|---:|---:|---:|---:|
| PtBlack | 3,573 | 294.37 | 529.99 | 18.696 | 2,433.180 |
| PtNano | 32 | 511.08 | 524.08 | 94.871 | 298,307.179 |

These are physically impossible for the documented ~30 bar test and are treated as data-acquisition artifacts. They are preserved in raw data and exported to `artifacts/pressure_outlier_rows.csv`; they must not be clipped and then silently treated as measured pressure.

The timing overlaps/extends the source-documented connection-error region but should not be assumed to be identical to every missing-data interval.

## Compact working dataset
A single memory-safe streaming pass over the approximately 1.5 GB of CSV data generated:
- 69,454 POL_GEIS rows;
- 22,126 corrected GC observations from H2_char;
- 25,392 actual EIS-frequency rows from the repeated 1 A / 12 A GEIS phases;
- 1,104 constant-current cycle summaries = 4 experiments x 2 current levels x 138 counters.

## Current-density reconciliation
Active area is 4 cm2.

The constant-current summaries independently reproduce:
- 12 A / 4 cm2 = approximately **3.0 A/cm2**;
- 1 A / 4 cm2 = approximately **0.25 A/cm2**.

The author-method POL_GEIS extraction recovered 16 curves per experiment, 17 points per curve, 1,088 total polarization points, with the highest step close to 3.0 A/cm2.

## Polarization QA item
At the final characterization cycle, isolated very low voltage values occur at the 0.02 A/cm2 step for PtBlack/Pt/C. Because neighboring current steps return to the expected electrolysis-voltage range, these points are treated as protocol-transition/outlier candidates and will not be used in a fitted polarization model until the underlying raw sequence is inspected.

## Current conclusion
The raw dataset is authentic, structurally consistent and suitable for analysis, but it contains protocol-driven missingness and specific sensor/data-acquisition artifacts that require phase-aware filtering. No global imputation or generic outlier clipping is justified.
