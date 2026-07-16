# Research and Design Basis — Post-Combustion CO2 Capture

## Engineering question
How do solvent circulation, absorber/stripper operating conditions and regeneration duty trade off against CO2 capture rate in a transparent DWSIM screening model?

## Public-source context
NETL describes post-combustion capture as separating dilute CO2 from low-pressure flue gas, typically about 13–15 vol% CO2 for pulverized-coal plants and 3–4% for natural-gas plants. The dilute concentration and near-atmospheric pressure make gas volume, absorber size and downstream compression important design constraints.

DOE/NETL pilot work uses absorber/stripper solvent systems and reports MEA as a baseline technology. National Carbon Capture Center testing reported MEA capture exceeding 90% in a coal-flue-gas slipstream. Modern projects continue to target higher capture and lower regeneration energy through solvent and heat-integration improvements.

## Portfolio reference case
Use a synthetic coal-like flue gas rather than a proprietary plant stream:
- CO2: 12.5 mol%
- N2: 76.0 mol%
- O2: 5.5 mol%
- H2O: 6.0 mol%
- pressure: 1.05 bar abs
- temperature: 40 C after cooling
- total dry/wet flow: selected for a 1 kmol/s-class screening basis and normalized in documentation

This composition is a simplified portfolio case informed by NETL's published 13–15% post-combustion CO2 range, not a copied plant stream.

## Capture target
Initial target: 90% CO2 removal for the screening case because DOE/NCCC MEA testing provides a public >90% baseline. Later sensitivities may include 85%, 90%, 95% and 97%.

## Solvent/model strategy
Start with an aqueous MEA-style absorber/stripper concept, but only use a DWSIM thermodynamic/electrolyte model if the installed open-source property packages support the required chemistry credibly. If rigorous electrolyte/amine chemistry is not available, use a transparent equilibrium/surrogate separation model and label it as such rather than claiming rigorous MEA kinetics.

## Verified DWSIM capability
The live 10.2.3 MCP server confirms Water, Carbon dioxide, Nitrogen, Oxygen, Monoethanolamine, Protonated Monoethanolamine and Ethanolamine Carbamate in the compound database. It also exposes AbsorptionColumn, DistillationColumn, HeatExchanger, Pump, Compressor and an Ideal Solution (Aqueous Electrolytes) property package. These capabilities justify attempting an amine-style model, but they do not by themselves prove that the required reactive equilibrium/interaction parameters are complete; chemistry validation remains a gate.

## Thermodynamic-model limitation discovered in research
DWSIM's open-source **Aqueous Electrolytes** package is based on Reaktoro and is designed around aqueous/gaseous equilibrium with a supported compound set. DWSIM's own support discussion explicitly notes that simply adding monoethanolamine is not sufficient because the Reaktoro package does not natively support MEA as a solvent/species model for conventional aqueous-MEA absorption. Literature-grade MEA capture models typically use a dedicated electrolyte-NRTL parameterization validated against VLE, speciation, enthalpy and heat-capacity data.

**Project decision:** do not claim a rigorous reactive 30 wt% MEA absorber/stripper in open-source DWSIM unless the needed reactions and interaction parameters are independently supplied and validated. The first DWSIM implementation should therefore be either (a) a clearly labeled surrogate/equilibrium separation case for flowsheet automation and energy integration, or (b) a non-reactive CO2-solvent demonstration, while the literature-grade MEA thermodynamics remain a documented research requirement.

## DWSIM flowsheet scope
1. Flue-gas feed and cooler.
2. Absorption column.
3. Rich/lean solvent loop.
4. Lean/rich heat exchanger.
5. Regenerator/stripper.
6. Reboiler/condenser duties.
7. CO2 product cooling/compression as a separate optional block.

## Primary sensitivities
- solvent-to-gas ratio
- absorber stages / equivalent contact
- lean solvent temperature
- stripper pressure
- reboiler duty
- heat-exchanger approach temperature
- CO2 capture target

## Validation gates
- carbon balance closure within 1% for converged cases
- total mass-balance closure within 0.5%
- capture rate independently calculated from feed/product CO2
- regeneration duty reported per kg or tonne CO2 captured
- non-converged column cases retained
- no claim of vendor-grade MEA performance without validated chemistry
