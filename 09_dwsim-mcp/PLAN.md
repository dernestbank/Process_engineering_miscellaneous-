---
title: "DWSIM-MCP — Agentic Process Simulation & Engineering Automation"
type: detailed-project-plan
track: Process Engineering
status: planned
created: 2026-08-26
updated: 2026-08-26
tags: [portfolio, evidence-building, career]
---
# Detailed Plan

## Outcome
Demonstrate: programmable process simulation, repeatable flowsheet execution, scenario automation, engineering-tool integration, structured result extraction, agentic workflows and reproducible technical reporting.

## Phase 0 — Scope and evidence contract
- [ ] Confirm the exact decision/question.
- [ ] Review SOURCE_SPEC.md and freeze a minimum credible scope.
- [ ] Populate references/SOURCES.md with source, date, license and intended use.
- [ ] Classify inputs as raw/public, synthetic, literature-derived, or calculated.
- [ ] Define units, conventions, assumptions and exclusions.
- [ ] Define validation criteria before implementation.
- [ ] Record important software/package versions.

## Phase 1 — Source-specific implementation
- [ ] inspect/open a DWSIM flowsheet and enumerate streams/unit operations
- [ ] read and update selected process inputs with validation and units
- [ ] run/solve simulations and detect convergence/failure states
- [ ] extract stream, equipment, energy and calculated result data into structured schemas
- [ ] run parameter sweeps / sensitivity studies with reproducible input sets
- [ ] compare scenarios and generate engineering summary tables/plots
- [ ] preserve assumptions, units, run status, warnings and traceable outputs
- [ ] optionally create or modify supported flowsheet objects only where the chosen DWSIM interface genuinely supports it
- [ ] generate a concise engineering report from validated simulation outputs

## Phase 2 — Technical validation
- [ ] Execute project-specific validation: end-to-end demo against a real local DWSIM instance, reproducible setup, successful and failed-case tests, unit/schema validation, scenario outputs, engineering reconciliation checks and a recruiter-readable demo.
- [ ] Add an independent calculation, benchmark, reference case, or reconciliation where possible.
- [ ] Add at least one negative/failure test where applicable.
- [ ] Check units, balances, constraints, or inventory completeness as appropriate.
- [ ] Re-run from clean inputs and verify reproducibility.
- [ ] Record uncertainty and limitations.

## Phase 3 — Recruiter-readable evidence
- [ ] Create one high-signal figure, dashboard, drawing, map, or artifact understandable in under 60 seconds.
- [ ] Write reports/technical-memo.md with problem, data, method, validation, result, limitation and recommendation.
- [ ] Export key artifacts to open formats where practical.
- [ ] Add concise results to README.md.
- [ ] Populate EVIDENCE.md with exact computed metrics only.

## Phase 4 — Interview and ATS packaging
- [ ] Write a 30-second explanation.
- [ ] Write a 2-minute technical explanation.
- [ ] Draft 2–3 resume bullets backed by exact artifacts.
- [ ] Record ATS keywords genuinely unlocked by implementation.
- [ ] Map likely interview questions to evidence.

## Phase 5 — GitHub/publication
- [ ] Remove secrets, private paths and restricted data.
- [ ] Verify setup from a clean environment.
- [ ] Run validation one final time.
- [ ] Verify links and visuals render correctly.
- [ ] Publish only after the evidence gate passes.
- [ ] Add final repo/demo link to EVIDENCE.md.

## Promotion gate
- [ ] Core scope implemented.
- [ ] Validation passed.
- [ ] Recruiter-readable artifact created.
- [ ] Technical memo completed.
- [ ] Evidence boundary preserved: first verify the actual automation API/interface available in the installed DWSIM version. Do not invent MCP tools around capabilities that DWSIM does not expose. Label experimental features honestly.
- [ ] Resume-safe claims reviewed against actual outputs.
