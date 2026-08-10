# Publication Candidate — Green Hydrogen Mini-FEED

## Active manuscript
`reports/preprint-v2.md`

Older drafts are historical and are not release candidates.

## Status
- Portfolio Evidence Gate: PASSED.
- Publication Quality Gate: NOT YET PASSED.
- Technical manuscript reconciliation: 29/29 checks passed.
- Core tests: 27/27 passed in normal and clean standard-library Python environments.
- Independent CoolProp validation: 6/6 passed.
- Publication figures: 5/5 SVGs parse successfully.
- Release-file scan: pass, no obvious private paths/secrets/private keys in selected files.

## Reproduce the core results

From the project root:

```text
python src/publication_upgrade.py
python src/generate_publication_figures.py
python tests/run_validation.py
python publication_validation/reconcile_preprint_v2.py
python src/build_publication_manifest.py
```

The core model and publication lifecycle/sensitivity calculations use the Python standard library only.

## Reproduce the independent real-fluid compressor check

Create a separate environment and install:

```text
pip install -r requirements-publication-validation.txt
```

Then run:

```text
python src/coolprop_compressor_validation.py
python publication_validation/test_coolprop_compressor_validation.py
```

The exact-basis CoolProp result is an independent validation layer and is intentionally not a core dependency.

## Key machine-readable artifacts
- `artifacts/publication_upgrade_summary.json`
- `artifacts/publication_doe_lifecycle_scenarios.csv`
- `artifacts/publication_oat_sensitivity.csv`
- `artifacts/publication_lhs_sensitivity.csv`
- `artifacts/coolprop_actual_basis_compressor_validation.json`
- `artifacts/publication_claim_ledger.csv`
- `artifacts/preprint_v2_reconciliation.json`
- `artifacts/publication_release_manifest.json`

## Publication figures
- `figures/publication_compressor_validation.svg`
- `figures/publication_actual_basis_realfluid.svg`
- `figures/publication_lifecycle_lcoh.svg`
- `figures/publication_oat_tornado.svg`
- `figures/publication_sensitivity_rank.svg`

## References and methods
- `references/publication.bib`
- `references/PUBLICATION_SOURCES.md`
- `docs/PUBLICATION_METHODS.md`
- `docs/LITERATURE_COMPARISON.md`
- `docs/SAFETY_STANDARDS_CONTEXT.md`

## Claim policy
A result should not appear in a public abstract, conclusion, CV bullet, or application statement unless it is represented in `artifacts/publication_claim_ledger.csv`.

The following original portfolio outputs are explicitly **not** publication headline claims:
- 2.209 MW as a dedicated electrolyzer cooling duty;
- 184.1 m2 as a validated cooling heat-exchanger design;
- 0.515 m separator diameter as a rigorous separator design;
- the modeled LCOH as a bankable/project-finance result;
- ISO/NFPA compliance.

## Remaining release blockers
1. Final authorship and affiliation.
2. Project-authored code/text license decision.
3. Public repository/archive and citation metadata if release is authorized.
4. Regenerate the final SHA-256 manifest after the above metadata is added.

No public release should occur until those items are resolved.
