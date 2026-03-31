# Typed MCP Setter Design — DWSIM 10.2.3

## Problem
The current official MCP server can add/connect unit operations and solve a flowsheet, but it does not expose the typed equipment specifications required for a physically meaningful compressor, cooler or rigorous distillation case. The preserved negative compressor test demonstrated that solver ok=true is not enough when default equipment specifications remain active.

## Authoritative source
Verified DWSIM source checkout:
- tag: v10.2.3
- commit: cffec26703b532620db8db97bc3f76742ad29a8e
- source root: D:\Apps\DWSIM\source\dwsim10

The existing FluentAPI already exposes typed builder methods, so the safest MCP extension is to wrap those methods rather than reflect arbitrary object properties.

## Existing typed APIs found

### CompressorBuilder
File: engine/DWSIM.FluentAPI/Builders/CompressorBuilder.cs

Supported typed operations:
- WithCalcMode(...)
- WithProcessPath(...)
- WithOutletPressure(Quantity)
- WithPressureIncrease(Quantity)
- WithPower(Quantity)
- WithAdiabaticEfficiencyPercent(double)
- WithPolytropicEfficiencyPercent(double)

### CoolerBuilder
File: engine/DWSIM.FluentAPI/Builders/CoolerBuilder.cs

Supported typed operations:
- WithCalcMode(...)
- WithOutletTemperature(Quantity)
- WithOutletVaporFraction(double)
- WithHeatRemoved(Quantity)
- WithTemperatureChange(Quantity)
- WithPressureDrop(Quantity)
- WithEfficiencyPercent(double)
- HeatRemovedKW read-back

### HeatExchangerBuilder
File: engine/DWSIM.FluentAPI/Builders/HeatExchangerBuilder.cs

Supported typed operations:
- WithCalculationMode(...)
- WithHotSidePressureDrop(Quantity)
- WithColdSidePressureDrop(Quantity)
- WithGlobalUA(double)
- WithExchangeArea(double)

### DistillationColumnBuilder
File: engine/DWSIM.FluentAPI/Builders/DistillationColumnBuilder.cs

Supported typed operations:
- WithNumberOfStages(int)
- WithTopPressure(Quantity)
- WithColumnPressureDrop(Quantity)
- WithFeed(stream, stage)
- WithDistillate / WithBottoms / WithVaporProduct
- WithCondenserDuty / WithReboilerDuty
- WithCondenserSpec(specType, value, units, compound)
- WithReboilerSpec(specType, value, units, compound)

## Recommended MCP extension surface

### dwsim_compressor_set_spec
Arguments:
- flowsheet_id
- name
- mode: outlet_pressure | pressure_increase | power
- value
- unit: Pa | kPa | bar | W | kW
- adiabatic_efficiency_pct optional
- polytropic_efficiency_pct optional

Validation:
- pressure/power value > 0 where applicable;
- efficiencies >0 and <=100;
- explicit unit conversion;
- reject unsupported modes;
- return the configured values and underlying calculation mode.

### dwsim_cooler_set_spec
Arguments:
- flowsheet_id
- name
- mode: outlet_temperature | heat_removed | temperature_change
- value + unit
- pressure_drop optional
- efficiency_pct optional

Validation:
- absolute temperature > 0 K;
- pressure drop nonnegative;
- efficiency in valid bounds.

### dwsim_distillation_configure
Arguments:
- flowsheet_id
- name
- number_of_stages
- top_pressure + unit
- pressure_drop + unit
- feed stage
- condenser spec type/value/unit/compound
- reboiler spec type/value/unit/compound

Validation:
- stage count >= 2;
- feed stage inside column bounds;
- pressure positive;
- specification strings restricted to a tested allowlist.

## Why not a generic property setter
The base UnitOpBuilder includes a Configure(Action<TObject>) escape hatch, but exposing arbitrary reflection/property assignment over MCP would:
- make unit safety difficult;
- allow invalid enum/property combinations;
- couple remote callers to internal DWSIM implementation details;
- increase the chance that a solver-successful run is physically nonsensical;
- make regression testing harder across DWSIM versions.

A small typed tool surface is safer and easier to validate.

## Required regression tests
1. Compressor 20 bar -> 200 bar, three-stage-equivalent single-stage screen, with a valid efficiency.
2. Reject compressor outlet pressure below inlet when compression mode is requested.
3. Cooler output temperature below feed temperature and positive removed heat.
4. Reject invalid temperature units/bounds.
5. Distillation column rejects feed stage outside number of stages.
6. Every configured run must return both solver status and physical-validity checks.

## Promotion rule
Do not use the extension in portfolio evidence until each new typed tool has:
- unit tests;
- one successful flowsheet integration test;
- one invalid-input test;
- read-back verification of configured values;
- independent engineering reconciliation where applicable.
