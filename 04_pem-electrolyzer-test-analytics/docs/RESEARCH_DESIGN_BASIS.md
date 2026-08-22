# Research and Design Basis — PEM Electrolyzer Test & Stack Performance Analytics

## Engineering question
How does a PEM water-electrolysis cell's voltage/current performance, hydrogen crossover and degradation evolve over repeated characterization/stress cycles, and how do those observations compare with public DOE performance/durability benchmarks?

## Primary experimental dataset
**Brundiers et al., Time-Resolved Performance and Stability of Different Gas Recombination Catalysts in PEM Water Electrolysis**  
Zenodo record: 10.5281/zenodo.19361280  
Concept DOI: 10.5281/zenodo.19361279  
License: CC BY 4.0  
Associated publication: 10.1039/d6ey00106h

### Source-derived experimental setup
- single-cell PEM water electrolyzer
- active area: 4 cm2
- membrane: Nafion N115
- cathode pressure: 30 bar absolute
- water temperature: 80 deg C
- long-term operation: approximately 1500 h
- four experiments: Reference, PtNano, PtBlack, Pt/C
- electrical signals sampled about every second
- GC hydrogen-in-oxygen measurements typically every ~1.5 minutes
- repeated polarization + GEIS characterization and accelerated-stress phases

### Key columns
- elapsed_time_s
- Temp_degC
- I_mA
- E_V
- freq_Hz
- Z_magnitude_Ohm
- Z_phase_deg
- conductivity_uScm
- pressure_bar_abs
- H2_uncorrected_vol_percent
- H2_corrected_vol_percent
- measurement_type
- measurement_type_counter

## DOE benchmark context
DOE's current PEM electrolysis target table provides these guideposts:

| Metric | 2022 status | 2026 target | Ultimate |
|---|---:|---:|---:|
| Stack performance | 2.0 A/cm2 @ 1.9 V/cell | 3.0 A/cm2 @ 1.8 V/cell | 3.0 A/cm2 @ 1.6 V/cell |
| Stack electrical efficiency | 51 kWh/kg H2 | 48 kWh/kg H2 | 43 kWh/kg H2 |
| Average degradation rate | 4.8 mV/kh | 2.3 mV/kh | 2.0 mV/kh |
| Lifetime | 40,000 h | 80,000 h | 80,000 h |
| System energy efficiency | 55 kWh/kg H2 | 51 kWh/kg H2 | 46 kWh/kg H2 |

These are technology-development targets, not acceptance criteria for the 4 cm2 research cell. They will be used only as external benchmark context.

## Proposed analysis workflow

### 1. Dataset QA and protocol parsing
- validate file checksums and schema;
- parse measurement_type / measurement_type_counter;
- quantify missingness by variable and experiment;
- preserve documented PtBlack/PtNano pressure/conductivity gap around 300-500 h;
- distinguish block temperature from reaction temperature.

### 2. Polarization analysis
For each repeated POL_GEIS block:
- convert current to current density using 4 cm2 active area;
- extract cell voltage vs current density;
- interpolate common current-density points only within each observed curve's range;
- track voltage at selected current densities over experiment time;
- calculate apparent voltage efficiency against reversible/thermoneutral references only if assumptions are explicitly stated.

### 3. Degradation tracking
- compare repeated polarization curves at matched current density;
- estimate dV/dt in mV/kh from robust regression;
- report confidence intervals / sensitivity to selected time windows;
- separate conditioning/transient periods from long-term trend;
- compare observed degradation magnitude with DOE status/target only as contextual benchmark.

### 4. Crossover / gas-recombination analysis
- use H2_corrected_vol_percent, not the uncorrected column;
- compare H2-in-O2 versus current, pressure/time and catalyst case;
- flag crossover safety interpretation carefully because this dataset is a research cell and gas analysis is protocol-dependent.

### 5. EIS diagnostics
- isolate rows where freq_Hz is populated;
- compare impedance magnitude/phase or derived resistance features across repeated GEIS blocks;
- do not fit equivalent-circuit parameters until data quality and frequency coverage are verified.

### 6. Simple performance model
Candidate model hierarchy:
1. empirical polarization regression as the primary portfolio model;
2. physics-informed semi-empirical model only if it improves held-out prediction and parameters remain identifiable;
3. external NatLabRockies electrolyzer model as a structural cross-check, not as measured data.

## Evidence gates
- all raw files checksum-verified against Zenodo metadata;
- current-density conversion reconciles with 4 cm2 area;
- no interpolation/extrapolation outside measured range without explicit label;
- degradation estimate reported with interval and window sensitivity;
- train/test split by characterization cycle or time, not random-row leakage;
- at least one failure test for malformed protocol/missing columns;
- all DOE comparisons labeled as benchmark context rather than pass/fail certification.

## Claim boundary
This is analysis of public single-cell research data. It is not proprietary stack-test ownership, full commercial-stack validation, or evidence of operating a megawatt-scale electrolyzer.
