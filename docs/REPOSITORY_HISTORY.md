# Repository History Narrative

This document describes how git history for the Process Engineering track is structured. Commits are grouped by **research milestone**, not by bulk workspace sync.

## Principles

1. **Research-first ordering** — design basis and `PLAN.md` precede `src/`, which precedes `artifacts/` and `reports/`.
2. **Validation before promotion** — tests and validation scripts land before evidence summaries.
3. **Failures preserved** — negative MCP tests and non-converged cases stay in history.
4. **No tooling noise** — `.venv/`, `__pycache__/`, agent `prompts/`, and Obsidian UI state are excluded via `.gitignore`.

## Timeline (6-month arc)

| Period | Focus |
|--------|-------|
| Mar 2026 | Repository scaffold, DWSIM environment docs, project charters |
| Mar–Apr 2026 | DWSIM-MCP probes, runtime bridge, smoke tests |
| Apr–May 2026 | Green hydrogen mini-FEED model, artifact generation, tests |
| May 2026 | Tennessee Eastman dataset + monitoring analysis |
| May–Jun 2026 | PEM electrolyzer analytics pipeline |
| Jun 2026 | Battery manufacturing digital-twin case |
| Jun–Jul 2026 | Scaffold projects (safety, controls, heat integration, DOE) |
| Jul–Aug 2026 | DWSIM extension research (CO₂ capture, solvent recovery, H₂ recycle) |
| Aug 2026 | Publication layer (project 01), cross-project evidence updates |

## Rebuilding history locally

History is generated from the current working tree using:

```powershell
cd D:\obsidian_notes\Course-notes\_Projects\01_Process_Engineering
.\scripts\repo-history\Build-ProcessEngineeringHistory.ps1
```

The script resets to an orphan branch, replays `commit-manifest.json`, and replaces `master`. **Do not run on a repo with unpushed work you cannot lose.**

## Verification

```powershell
git log --graph --oneline --date=short -20
git log --stat --oneline -5
git status   # should be clean after rebuild
```
