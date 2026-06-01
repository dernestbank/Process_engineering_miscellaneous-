# Raw Data Manifest — Brundiers PEMWE Degradation Dataset

## Source
- Record: Zenodo 10.5281/zenodo.19361280
- Concept DOI: 10.5281/zenodo.19361279
- Associated publication: 10.1039/d6ey00106h
- License: CC BY 4.0
- Retrieved: 2026-08-29

## Archive integrity
- File: `data/raw/pem_water_electrolysis_degradation_data.zip`
- Published size: **199,357,168 bytes**
- Local size: **199,357,168 bytes**
- Published MD5: `b161b3a2eb0d655266bd13618da386a7`
- Local MD5: `B161B3A2EB0D655266BD13618DA386A7`
- Integrity result: **PASS**

## Extracted files
| File | Local bytes | Purpose |
|---|---:|---|
| Reference_dataset.csv | 379,768,609 | Reference experiment, no GRC layer |
| PtNano_dataset.csv | 371,541,251 | PtNano GRC experiment |
| PtBlack_dataset.csv | 374,287,032 | PtBlack GRC experiment |
| PtC_dataset.csv | 377,989,432 | Pt/C GRC experiment |
| dataset_example_analysis.ipynb | 732,696 | Author-provided loading/filtering/EDA workflow |
| readMe_dataset_documentation.pdf | 199,208 | Author-provided dataset documentation |

## Source-defined raw schema
The CSV header contains 13 raw fields:

1. elapsed time in s
2. Temp in degC
3. I in mA
4. E in V
5. freq in Hz
6. Z_magnitude in Ohm
7. Z_phase in deg
8. conductivity in uS/cm
9. pressure in bar abs
10. H2_uncorrected in vol.%
11. H2_corrected in vol.%
12. measurement_type
13. measurement_type_counter

The authors' notebook adds a derived `elapsed_h` column, so its loaded tables show 14 columns.

## Author-notebook reference counts
These values are source-derived from the executed outputs embedded in the provided notebook and will be independently verified by the streaming profiler.

| Experiment | Rows | Duration |
|---|---:|---:|
| Reference | 5,904,798 | ~1,515 h |
| PtNano | 5,948,728 | ~1,515 h |
| PtBlack | 6,003,898 | ~1,521 h |
| Pt/C | 5,906,897 | ~1,505 h |

Protocol-counter reference:
- POL_GEIS: 16 per experiment
- H2_char: 8 per experiment
- CstC_12A: 138 per experiment
- GEIS_12A: 138 per experiment
- CstC_1A: 138 per experiment
- GEIS_1A: 138 per experiment
- pressure_build_up: 1 per experiment
- conditioning: 1 per experiment
- CV_cycles / OCV: 133 for Reference and Pt/C; 138 for PtNano and PtBlack

## Analysis provenance rule
Raw files are immutable. Compact derived characterization extracts are written to `data/processed/` and must retain:
- experiment name,
- elapsed time,
- measurement_type,
- measurement_type_counter,
- original measured values needed for the derived metric.

No blank/intermittent EIS or GC values are blanket-imputed because their missingness is protocol-driven.
