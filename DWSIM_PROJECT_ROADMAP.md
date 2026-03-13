# DWSIM Process Engineering Roadmap

## Role in the current priority sprint
DWSIM is now a shared simulation platform for the Process Engineering track. It does not replace project-specific validation or automatically make a project complete.

### Existing priority projects to upgrade
1. **Green Hydrogen Mini-FEED**: add a DWSIM BOP validation case for compression, cooling and gas handling; reconcile against the completed Python screen.
2. **DWSIM-MCP**: integrate the official DWSIM 10.2.3 MCP server, validate tool schemas, successful and failed solves, parameter sweeps and structured result extraction.
3. **Battery Manufacturing Process Optimization Digital Twin**: use DWSIM for a synthetic solvent-recovery / thermal-processing subcase where thermodynamics adds value; keep manufacturing throughput/quality analytics in Python.
4. **Tennessee Eastman Monitoring & RCA**: keep the canonical TE benchmark model separate; use DWSIM only for selected process-dynamics demonstrations, not as a fake TE simulator.
5. **Electrolyzer Test Analytics**: keep stack/test analytics data-driven; use DWSIM only for BOP thermal/compression context where useful.

## Additional DWSIM projects of interest
### 10. CO2 Capture and Amine Regeneration
- Absorber/stripper process design and solvent/energy sensitivity.
- Evidence: mass balance, CO2 capture rate, reboiler duty, solvent circulation sensitivity, convergence envelope and energy-reduction options.
- Strong for process design, decarbonization, EPC and energy-transition roles.

### 11. Solvent Recovery Distillation and Heat Integration
- Synthetic solvent recovery train with rigorous distillation and heat-exchanger integration.
- Evidence: product purity/recovery, reflux/stage/feed sensitivity, condenser/reboiler duties, heat-integration savings and column convergence diagnostics.
- Can later become the DWSIM subcase for battery NMP recovery.

### 12. Hydrogen Recycle, Compression and Separation Train
- Generic public/synthetic hydrogen-rich recycle loop with separator, purge and multistage compression.
- Evidence: recycle convergence, hydrogen recovery, purge tradeoff, compressor duty and sensitivity to pressure/impurities.
- Explicitly not an employer or refinery flowsheet.

## Later optional ideas
- Natural gas dehydration / processing
- Methanol synthesis from CO2 hydrogenation
- Steam methane reforming with heat recovery
- Dynamic separator pressure/level control
- Extractive distillation and solvent selection
- Waste-heat recovery / utility optimization

## Portfolio discipline
Only projects 1-5 above are part of the current Process Engineering priority five. Projects 10-12 are initialized as a DWSIM extension backlog and should not displace completion of the 25-project sprint unless explicitly reprioritized.
