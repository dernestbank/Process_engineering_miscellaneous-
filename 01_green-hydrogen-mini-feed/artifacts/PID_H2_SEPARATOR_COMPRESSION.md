# P&ID-Level Node — Hydrogen Separation and Compression

**Document type:** portfolio P&ID-level instrumentation narrative, not an IFC drawing.

## Node boundary
From electrolyzer hydrogen outlet through V-101 hydrogen/water separator, product-polishing boundary, and three-stage K-101 compression to the 351 bar(abs) product header.

## Equipment and tags
- **V-101** — hydrogen/water separator.
- **K-101 A/B/C** — conceptual three-stage hydrogen compression train with interstage cooling.
- **HX-101** — electrolyzer/cooling-loop heat exchanger.
- **P-101 A/B** — DI-water feed pump duty/standby concept.
- **AI-101** — product H2 quality / cross-contamination analyzer boundary.
- **PIT-101 / PIC-101** — hydrogen separator/header pressure indication and control.
- **LIT-101 / LIC-101** — separator liquid level indication/control.
- **PSHH-101** — high-high pressure protective trip input.
- **LSHH-101** — high-high separator liquid level protective trip input.
- **TT-201A/B/C** — compressor-stage discharge temperature monitoring.
- **PIT-201A/B/C** — compressor-stage pressure monitoring.
- **GD-101** — fixed hydrogen gas detection boundary for enclosed/partially enclosed area.
- **ESD-001** — package emergency-shutdown interface.

## Line/instrument narrative
1. Electrolyzer H2 outlet enters V-101 through an isolation valve and upstream pressure indication.
2. V-101 liquid level is controlled by LIC-101 to the package water-return/drain boundary. A separate LSHH-101 protective input prevents liquid carryover.
3. Gas leaves the separator through the product-quality analyzer boundary AI-101 and proceeds to K-101.
4. Header pressure control coordinates production/compression demand. Exact vendor recycle/minimum-flow logic is deliberately not specified.
5. Each compression stage has pressure and temperature monitoring and interstage cooling. Vendor protection logic governs stage trips.
6. PSHH-101, confirmed hydrogen detection, ventilation failure where applicable, vendor gas-quality trip, or ESD demand sends the package to the vendor-defined safe state.
7. Relief valves, vent headers, hazardous-area classification, SIL allocation, setpoints, and voting are **not** sized or claimed in this portfolio case.

## Preliminary cause-and-effect matrix
| Initiating condition | Alarm | Automatic protective action | Operator follow-up |
|---|---|---|---|
| V-101 high level | Yes | Increase/enable liquid removal per final design | Confirm drain/return path |
| V-101 high-high level | Yes | Stop/limit H2 flow to compression per package logic | Inspect separator and downstream |
| H2 header high-high pressure | Yes | Curtail electrolyzer / isolate per approved package logic | Verify downstream restriction |
| H2 detected above approved trip threshold | Yes | ESD/ventilation response per approved design | Evacuate/verify source per site procedure |
| Ventilation unavailable where credited | Yes | Inhibit startup or trip per approved design | Restore ventilation |
| Compressor discharge high temperature | Yes | Vendor compressor protective shutdown | Inspect cooling/stage condition |
| Off-spec gas / cross-contamination | Yes | Isolate product and vendor-defined safe shutdown | Diagnose stack/process condition |

## Evidence boundary
This artifact demonstrates node definition, instrumentation thinking, and safeguarding logic without claiming a code-stamped or construction-ready P&ID.
