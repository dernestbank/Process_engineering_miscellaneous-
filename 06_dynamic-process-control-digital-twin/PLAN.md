---
title: "Dynamic Process Control Digital Twin"
type: detailed-project-plan
track: Process Engineering
status: planned
created: 2026-08-26
updated: 2026-08-26
tags: [research, reproducibility]
---
# Detailed Plan

## Outcome
Demonstrate: dynamic behavior, PID loops, disturbances, control narratives and process-control troubleshooting.

## Phase 0 — Scope and evidence contract
- [ ] Confirm the exact decision/question.
- [ ] Review SOURCE_SPEC.md and freeze a minimum credible scope.
- [ ] Populate references/SOURCES.md with source, date, license and intended use.
- [ ] Classify inputs as raw/public, synthetic, literature-derived, or calculated.
- [ ] Define units, conventions, assumptions and exclusions.
- [ ] Define validation criteria before implementation.
- [ ] Record important software/package versions.

## Phase 1 — Source-specific implementation
- [ ] choose a CSTR/heat-exchanger/separator or distillation case
- [ ] model level/flow/temperature/pressure behavior
- [ ] implement PID control
- [ ] apply disturbances/setpoint changes
- [ ] compare tuning strategies
- [ ] document loop behavior and failure modes
- [ ] produce a simplified P&ID/control narrative

## Phase 2 — Technical validation
- [ ] Execute project-specific validation: Define an independent benchmark, reconciliation, or test appropriate to the project.
- [ ] Add an independent calculation, benchmark, reference case, or reconciliation where possible.
- [ ] Add at least one negative/failure test where applicable.
- [ ] Check units, balances, constraints, or inventory completeness as appropriate.
- [ ] Re-run from clean inputs and verify reproducibility.
- [ ] Record uncertainty and limitations.

## Phase 3 — Results and communication
- [ ] Create one concise figure, dashboard, drawing, map, or artifact that communicates the main result.
- [ ] Write reports/technical-memo.md with problem, data, method, validation, result, limitation and recommendation.
- [ ] Export key artifacts to open formats where practical.
- [ ] Add concise results to README.md.
- [ ] Populate EVIDENCE.md with exact computed metrics only.

## Phase 4 — Technical synthesis
- [ ] Write a concise results summary.
- [ ] Write a technical methods-and-limitations summary.
- [ ] Record 2–3 validated findings backed by exact artifacts.
- [ ] Record technical capabilities that are actually implemented and tested.
- [ ] Map unresolved technical questions to supporting evidence or follow-up work.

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
- [ ] Summary artifact created.
- [ ] Technical memo completed.
- [ ] Evidence boundary preserved: project-level controls experience; do not claim DCS/PLC plant ownership.
- [ ] Validated claims reviewed against actual outputs.
