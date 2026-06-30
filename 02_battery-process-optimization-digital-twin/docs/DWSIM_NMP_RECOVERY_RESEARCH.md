# DWSIM Subcase Research — Battery Cathode Drying and NMP Recovery

## Why DWSIM belongs in this project
The main Battery Manufacturing Digital Twin should remain a manufacturing/process-analytics project. DWSIM will support only the thermodynamic solvent-recovery subcase where vaporization, condensation, recycle and utility duties add real process-engineering value.

## Public research basis
Argonne reports that conventional wet cathode processing uses N-methylpyrrolidone (NMP), that drying is energy-intensive, and that solvent recovery requires additional equipment and operating cost. Argonne's technical/economic study found that moving from NMP to water can reduce electrode drying/solvent-recovery processing cost by up to about 2x in the studied plant context and reduce associated capital equipment by millions of dollars.

DOE battery-manufacturing work similarly identifies NMP drying and recovery as major energy/capital burdens and evaluates water-based or solvent-free alternatives.

## Proposed DWSIM subcase
Synthetic NMP recovery train:
1. NMP-rich vapor/air or simplified NMP-water feed.
2. Cooling/condensation.
3. Phase separation if supported by the selected property package.
4. Distillation or polishing step to produce recyclable NMP.
5. Recycle/purge logic.
6. Heat-recovery option around condenser/reboiler duties.

## First modeling choice
Use a simplified binary NMP-water recovery case for rigorous phase-equilibrium and distillation work. Keep dryer airflow/flammability constraints outside DWSIM initially and document them as process-safety/design context.

## Metrics
- NMP recovery %
- NMP product purity
- condenser duty
- reboiler duty
- kWh or MJ per kg NMP recovered
- recycle/purge rate
- sensitivity to feed NMP concentration, reflux ratio and column stages
- heat-integration energy reduction

## Validation
- component and total mass balance closure
- product recovery independently calculated
- energy duty checked against latent/sensible lower-bound calculations
- phase-equilibrium/property-package choice documented
- no claim that the simplified binary case reproduces a complete battery dryer/recovery plant
