# Data Quality and Analysis Rules

## Source-documented issues
1. EIS and gas-analysis columns are intentionally sparse outside their measurement phases.
2. Pressure and conductivity data are partially unavailable for PtBlack and PtNano around 300-500 h due to a temporary connection error.
3. Temp_degC is cell-block temperature, not exact reaction temperature.
4. High-current self-heating can shift measured block temperature.
5. H2_corrected_vol_percent is the source-recommended crossover variable; the uncorrected value should not be used for conclusions.

## Project rules
- Never blanket-fill NaNs across measurement types.
- Filter by measurement_type before computing phase-specific metrics.
- Keep raw archive immutable.
- Create derived tables under data/processed.
- Every derived table must include source experiment and measurement_type_counter.
- Degradation fits must use repeated equivalent characterization points.
- Report number of curves/points contributing to every degradation or crossover metric.
- Keep sample/cell conclusions separate from stack/system implications.

## DOE benchmark use
DOE targets are external guideposts. Do not say this public experimental cell "passes" or "fails" DOE commercial stack/system targets unless the metric and test basis are directly comparable.
