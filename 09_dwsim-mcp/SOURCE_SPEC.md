---
title: "DWSIM-MCP — Agentic Process Simulation & Engineering Automation"
type: source-specification
track: Process Engineering
status: planned
created: 2026-08-26
updated: 2026-08-26
tags: [portfolio, evidence-building, career]
---
# Source Specification

Source plan: /Users/user/Documents/obsidian_vaults/obsi_course_notes/Proposals&Applications/Jobs/01Job_App_workspace/Certifications & Learning/Process Engineering Portfolio Sprint - 2026-08-26.md

The block below is the project-specific scope of record.

## [ ] 9. DWSIM-MCP — Agentic Process Simulation & Engineering Automation
**Type:** Software integration + process-simulation automation + engineering validation project.  
**Primary targets:** process-design/EPC roles, hydrogen/energy R&D, process-systems engineering, digital engineering, technical software/FDE and AI-enabled engineering roles.  
**Gap closed:** programmable process simulation, repeatable flowsheet execution, scenario automation, engineering-tool integration, structured result extraction, agentic workflows and reproducible technical reporting.

**Core concept:** build an MCP server that allows an AI agent to interact with a real DWSIM installation through a verified supported automation/interface route. The project should prove engineering usefulness, not merely expose generic software commands.

**Target capabilities after interface verification:**
- inspect/open a DWSIM flowsheet and enumerate streams/unit operations
- read and update selected process inputs with validation and units
- run/solve simulations and detect convergence/failure states
- extract stream, equipment, energy and calculated result data into structured schemas
- run parameter sweeps / sensitivity studies with reproducible input sets
- compare scenarios and generate engineering summary tables/plots
- preserve assumptions, units, run status, warnings and traceable outputs
- optionally create or modify supported flowsheet objects only where the chosen DWSIM interface genuinely supports it
- generate a concise engineering report from validated simulation outputs

**Required demonstration workflows:**
1. Use DWSIM-MCP to execute part of the **Green Hydrogen Mini-FEED** scenario workflow.
2. Run a parameter sweep with mass/energy-balance reconciliation and convergence checks.
3. Demonstrate an agent request such as “compare three operating scenarios and explain the process/economic tradeoff,” with inspectable tool calls/results.
4. Export structured results, figures and an engineering memo without hiding failed/non-converged runs.

**GitHub:** YES — preferably a dedicated public repo such as `dwsim-mcp`, plus example DWSIM cases that are legally distributable. Include install/setup, supported DWSIM version(s), architecture, MCP tool schemas, validation tests, screenshots/GIF/demo, example prompts and limitations.

**Implementation boundary:** first verify the actual automation API/interface available in the installed DWSIM version. Do not invent MCP tools around capabilities that DWSIM does not expose. Label experimental features honestly.

**Promotion evidence:** end-to-end demo against a real local DWSIM instance, reproducible setup, successful and failed-case tests, unit/schema validation, scenario outputs, engineering reconciliation checks and a recruiter-readable demo.

**ATS unlocked after completion:** DWSIM, process simulation automation, process systems engineering, engineering software integration, scenario analysis, sensitivity analysis, mass and energy balances, agentic AI, MCP, Python/.NET integration where actually used, validation, technical automation.
