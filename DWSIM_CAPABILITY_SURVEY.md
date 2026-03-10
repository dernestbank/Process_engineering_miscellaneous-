# DWSIM 10.2.3 Live Capability Survey

Verified 2026-08-29 through the authenticated Docker/Caddy MCP route.

## Server
- MCP tools: 28
- Compound database entries returned: 1,611
- Unit-operation types returned: 40

## Compounds confirmed for planned projects
- Water
- Hydrogen
- Methane
- Nitrogen
- Carbon dioxide
- Oxygen
- N-methyl-2-pyrrolidone
- Monoethanolamine
- Protonated Monoethanolamine (ion)
- Ethanolamine Carbamate (ion)

## Property packages confirmed
- Peng-Robinson (PR)
- Peng-Robinson 1978 variants
- Soave-Redlich-Kwong (SRK)
- NRTL
- UNIQUAC
- Wilson
- UNIFAC variants
- Ideal Solution (Aqueous Electrolytes)
- CoolProp
- Steam Tables (IAPWS-IF97)
- GERG-2008
- PC-SAFT
- CAPE-OPEN

## Unit operations confirmed
Relevant planned-project support includes:
- AbsorptionColumn
- DistillationColumn
- ShortcutColumn
- Compressor
- Cooler
- Heater
- HeatExchanger
- Mixer / Splitter
- Pump / Valve / Pipe
- Vessel / Tank
- ComponentSeparator
- Conversion / Equilibrium / Gibbs reactors
- CSTR / PFR
- WaterElectrolyzer
- PEMFuelCell

## Project implications
### CO2 capture
Monoethanolamine, CO2, water, N2 and O2 are present, and AbsorptionColumn is supported. The presence of aqueous-electrolyte species/package does **not** prove that rigorous reactive MEA chemistry is already parameterized correctly. Validate equilibrium/reaction chemistry before claiming rigorous MEA performance.

### NMP recovery
N-methyl-2-pyrrolidone and Water are present. NRTL and UNIQUAC are available, so the next task is to verify binary interaction parameters and VLE behavior before column design.

### Hydrogen recycle/compression
Hydrogen, methane, nitrogen and carbon dioxide are present. Peng-Robinson and SRK are available and Compressor/Cooler/Splitter/Vessel operations are supported, making the planned recycle/compression case directly implementable.

## Evidence
Raw capability survey: D:\Apps\DWSIM\docker\capability-survey.json
