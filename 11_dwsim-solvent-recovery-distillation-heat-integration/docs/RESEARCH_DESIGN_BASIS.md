# Research and Design Basis — Solvent Recovery

## Decision question
What column design and heat-integration choices minimize energy while meeting a defined solvent-recovery purity and recovery target?

## Battery-manufacturing relevance
Argonne identifies NMP drying and solvent recovery as energy- and equipment-intensive parts of conventional cathode manufacturing. Its technical/economic work compares NMP and water-based electrode processing and reports substantial potential savings from eliminating NMP recovery equipment.

## Portfolio modeling choice
Use a binary NMP-water recovery case as the first rigorous DWSIM model. This isolates thermodynamics and separation design from full dryer airflow, VOC control, adsorption and plant safety systems.

## Initial synthetic feed
A first screening basis can use:
- total feed: 1000 kg/h
- NMP: 70 wt%
- water: 30 wt%
- near-atmospheric feed pressure
- feed temperature selected from a cooled condensate/recovery stream

These values are synthetic and will be sensitivity variables, not claims about a real battery plant.

## Candidate product objective
- NMP-rich bottoms: >=99 wt% NMP screening target
- NMP recovery: >=95% screening target
These are engineering portfolio targets to test feasibility, not published battery-plant specifications.

## Thermodynamics
The live DWSIM 10.2.3 MCP capability survey confirms both `N-methyl-2-pyrrolidone` and `Water` in the compound database, plus NRTL and UNIQUAC property packages and a DistillationColumn unit operation. This verifies software availability but not binary interaction quality. The next gate is to inspect/validate NMP-water VLE behavior and interaction parameters before accepting a rigorous column result; otherwise use a clearly labeled approximation.

## External VLE validation basis
Open experimental literature provides water-NMP VLE data at 101.3 kPa and reports successful NRTL correlation with RMS deviations below 0.48 K in equilibrium temperature and 0.005 in water vapor-phase mole fraction for the studied data set. Additional isothermal VLE work at 343.15-380.15 K also reports satisfactory NRTL modeling. These data provide a direct validation target for the DWSIM property-package choice before any column result is trusted.

**Validation decision:** compare DWSIM NRTL predictions at selected published compositions/temperatures against the open VLE data before building the full recovery column. If interaction parameters are missing or predictions materially disagree, test UNIQUAC/UNIFAC and document the discrepancy rather than tuning to the desired product purity.

## Main sensitivities
- feed NMP fraction
- column stages
- reflux ratio
- operating pressure
- feed stage
- feed thermal condition
- heat-exchanger approach temperature

## Evidence metrics
NMP recovery, NMP purity, water carryover, reboiler duty, condenser duty, duty per kg NMP recovered, heat-recovery reduction, convergence rate and mass-balance closure.
