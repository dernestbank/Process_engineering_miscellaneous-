# Process Engineering Research Track

Portfolio evidence for process design, manufacturing analytics, fault detection, electrochemical testing, process safety, controls, heat integration, DOE/tech-transfer, and DWSIM automation.

This repository is organized as **independent project folders** with shared conventions: `About.md` → `PLAN.md` → `STATUS.md` → `EVIDENCE.md`, plus reproducible `src/`, `data/`, `artifacts/`, and `reports/` where applicable.

## Projects

| # | Folder | Focus | Maturity |
|---|--------|-------|----------|
| 01 | [green-hydrogen-mini-feed](01_green-hydrogen-mini-feed/) | Balance-of-plant mini-FEED, utilities, validation | Artifacts + publication layer |
| 02 | [battery-process-optimization-digital-twin](02_battery-process-optimization-digital-twin/) | Synthetic manufacturing case, defect pareto | Runnable + partial results |
| 03 | [tennessee-eastman-process-monitoring](03_tennessee-eastman-process-monitoring/) | TE benchmark monitoring / RCA | Data + early analysis |
| 04 | [pem-electrolyzer-test-analytics](04_pem-electrolyzer-test-analytics/) | Public electrolyzer dataset analytics | Runnable + substantial results |
| 05 | [process-safety-hazop-lopa-case](05_process-safety-hazop-lopa-case/) | HAZOP / LOPA case study | Scaffold |
| 06 | [dynamic-process-control-digital-twin](06_dynamic-process-control-digital-twin/) | Controls digital twin | Scaffold |
| 07 | [sustainable-manufacturing-heat-integration](07_sustainable-manufacturing-heat-integration/) | Pinch / heat integration | Scaffold |
| 08 | [process-development-doe-tech-transfer](08_process-development-doe-tech-transfer/) | DOE + tech transfer | Scaffold |
| 09 | [dwsim-mcp](09_dwsim-mcp/) | DWSIM MCP probes, runtime, validation | Runnable + MCP evidence |
| 10 | [dwsim-co2-capture-amine-regeneration](10_dwsim-co2-capture-amine-regeneration/) | Amine CO₂ capture study | Research docs |
| 11 | [dwsim-solvent-recovery-distillation-heat-integration](11_dwsim-solvent-recovery-distillation-heat-integration/) | Solvent recovery / distillation | Research docs |
| 12 | [dwsim-hydrogen-recycle-compression-separation](12_dwsim-hydrogen-recycle-compression-separation/) | H₂ recycle / compression | Research docs + negative test |

## Recommended build sequence

1. **DWSIM foundation** — [DWSIM_SETUP.md](DWSIM_SETUP.md), [09_dwsim-mcp](09_dwsim-mcp/)
2. **Green hydrogen mini-FEED** — [01_green-hydrogen-mini-feed](01_green-hydrogen-mini-feed/)
3. **Battery digital twin** — [02_battery-process-optimization-digital-twin](02_battery-process-optimization-digital-twin/)
4. **Tennessee Eastman monitoring** — [03_tennessee-eastman-process-monitoring](03_tennessee-eastman-process-monitoring/)
5. **Electrolyzer test analytics** — [04_pem-electrolyzer-test-analytics](04_pem-electrolyzer-test-analytics/)

DWSIM extension backlog: projects 10–12. See [DWSIM_PROJECT_ROADMAP.md](DWSIM_PROJECT_ROADMAP.md).

## DWSIM environment

| Document | Purpose |
|----------|---------|
| [DWSIM_SETUP.md](DWSIM_SETUP.md) | Installed version, paths, MCP Docker smoke test |
| [DWSIM_CAPABILITY_SURVEY.md](DWSIM_CAPABILITY_SURVEY.md) | Live capability survey |
| [DWSIM_PROJECT_ROADMAP.md](DWSIM_PROJECT_ROADMAP.md) | Integration plan across projects |

## Reproducing work

Each project with runnable code includes its own `README.md` and validation entry points (typically `tests/`). Use a project-local virtual environment; repository `.gitignore` excludes `.venv/`, caches, and agent scratch directories.

```powershell
cd 01_green-hydrogen-mini-feed
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-publication-validation.txt  # when present
python -m pytest tests/
```

## Evidence boundaries

- Synthetic and public data are labeled in project `SOURCE_SPEC.md` / `references/SOURCES.md`.
- Resume-ready claims belong only in `EVIDENCE.md` after validation gates pass.
- DWSIM MCP capabilities are verified experimentally; failed cases are preserved.

## Repository history

Commit history is organized around research milestones (design basis → implementation → validation → artifacts → reports). See [docs/REPOSITORY_HISTORY.md](docs/REPOSITORY_HISTORY.md).
