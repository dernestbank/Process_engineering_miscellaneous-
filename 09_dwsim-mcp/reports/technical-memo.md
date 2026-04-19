# Technical Memo — DWSIM-MCP Green Hydrogen BOP Compression Validation

## Objective
Demonstrate that the official DWSIM 10.2 MCP server can support a real, reproducible process-engineering workflow—not merely software-control commands—by running a Green Hydrogen Mini-FEED balance-of-plant compression sensitivity, preserving a physically invalid solver-success case, and independently reconciling the valid compressor duty.

## Verified environment
The workflow uses DWSIM 10.2.3 and the official `ghcr.io/danwbr/dwsim-mcp:10.2` headless server in the local `mcp-stack`. Live MCP discovery returns 28 tools. Project cases are mounted from `D:\Apps\DWSIM\projects` to `/workspace`. The official source confirms that material-stream conditions can be changed through `dwsim_stream_set_conditions`, while the current unit-operation tool surface can add/connect/read compressors but does not provide a generic compressor specification setter.

## Engineering case
The validated subset models pure-H2 adiabatic compression from 20 bar and 308.15 K to 200 bar at 75% adiabatic efficiency. The production-rate sensitivity uses the already validated Mini-FEED scale points of 750, 1500, 3000 and 6000 kg H2/day.

Because the official MCP cannot set compressor outlet-pressure specifications, a preconfigured `.dwxmz` case is used. It was derived from the preserved MCP-created negative case by changing the compressor `POut` XML value from the default 101325 Pa to 20,000,000 Pa. That preconfiguration is explicitly documented and is not represented as an MCP capability. Subsequent loading, stream-condition changes, solving, diagnostics and result extraction are performed through the official MCP.

## Live DWSIM-MCP results
All four Mini-FEED scenarios solve with zero reported solver errors and zero diagnostics warnings, pass the independent physical-validity gates, and close material mass flow to less than 1e-9 kg/s.

| H2 production | DWSIM compressor duty | Outlet temperature | Outlet pressure |
|---:|---:|---:|---:|
| 750 kg/day | 49.1311 kW | 690.2949 K | 200 bar |
| 1500 kg/day | 98.2623 kW | 690.2949 K | 200 bar |
| 3000 kg/day | 196.5245 kW | 690.2949 K | 200 bar |
| 6000 kg/day | 393.0491 kW | 690.2949 K | 200 bar |

At fixed inlet state, pressure ratio and efficiency, duty scales linearly with H2 mass flow, as expected for this steady compressor model.

## Independent duty reconciliation
The independent screen uses the NIST Chemistry WebBook Shomate heat-capacity coefficients for gaseous H2 over 298-1000 K. Heat capacity at the inlet is used to estimate gamma; an ideal-gas isentropic outlet temperature is corrected by the 75% compressor efficiency, and a temperature-averaged Shomate heat capacity estimates the enthalpy/duty requirement.

The corresponding independent duties are 48.4812, 96.9625, 193.9249 and 387.8499 kW. DWSIM is 1.3405% higher at each scale point; the maximum absolute reconciliation difference is therefore 1.3405%, comfortably inside the predeclared 5% engineering screen.

This reconciliation is intentionally approximate: DWSIM's Peng-Robinson thermodynamic calculation is not expected to match a simplified ideal-gas average-Cp calculation exactly.

## Negative validation case
The preserved default compressor case is deliberately run through the same official MCP workflow. It returns `ok=true`, zero solver errors and no diagnostics warnings, yet sends a 20 bar / 308.15 K feed to 1.01325 bar / 40.316 K with -334.953 kW compressor duty.

The independent engineering gate rejects that result because:
- outlet pressure is lower than inlet pressure;
- the intended 200 bar pressure target is not met;
- temperature decreases rather than increasing under intended adiabatic compression;
- compressor duty is negative;
- pressure increase is negative.

Mass balance alone still closes. This result demonstrates why automated process simulation requires physical-validity checks in addition to software solver status.

## Reproducibility and validation
`src/green_h2_bop_mcp.py` performs the live official-MCP sweep, diagnostics, XML result extraction, independent NIST-Shomate reconciliation, negative-control evaluation and artifact generation. The generated JSON/CSV and SVG are preserved under `artifacts/` and `figures/`.

A separate evidence-package regression check, `tests/validate_green_h2_bop.py`, passed 12/12 checks, including scenario count, official 28-tool evidence, solver/diagnostics status, physical gates, mass balance, reconciliation tolerance, monotonic duty scaling, negative-control behavior, preserved case files, CSV existence and SVG parsing.

## Limitations and claim boundary
- The official MCP server is DWSIM software; this project does not claim authorship of it.
- Compressor outlet-pressure specification is preconfigured in the case because the current official MCP has no generic unit-operation property setter.
- The demonstration is a hydrogen compression BOP subset, not a complete electrolyzer facility flowsheet.
- The direct 20-to-200 bar single-stage result has a high discharge temperature (~690 K); a commercial design would normally evaluate staged compression/intercooling and equipment constraints. This project uses it as a transparent validation case, not a final compressor design recommendation.
- The independent duty calculation is a screening reconciliation, not a replacement for rigorous thermodynamic simulation.
- Legacy DWSIM 9.0.3 Automation3 files remain in the workspace as historical exploration but are excluded from final 10.2 evidence claims.

## Engineering conclusion
The official DWSIM 10.2 MCP can support a defensible agentic process-simulation workflow when the automation layer is paired with preconfigured equipment specifications, explicit solver diagnostics, independent physics gates and engineering reconciliation. For the validated Green-H2 compression subset, four production-scale scenarios pass all gates with DWSIM duty within 1.34% of an independent H2 ideal-gas screen, while a deliberately bad compressor specification proves that solver success alone is insufficient.
