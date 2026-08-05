# Data and Code Availability

## Data classification
This project does not use private employer, plant, university, or customer data.

Inputs are classified as:
- **public source-derived benchmarks:** DOE PEM technology status/targets, current standards context, literature findings;
- **project-authored assumptions:** plant scale, availability, electricity price scenarios, installation factor, water price, compression basis, screening equipment assumptions;
- **calculated outputs:** material/energy screens, compressor calculations, lifecycle LCOH scenarios, sensitivity outputs;
- **cross-project validation evidence:** DWSIM-MCP compressor validation artifacts.

## Raw/public data
There is no raw experimental or plant dataset required to reproduce the core calculations.

Public benchmark values are transcribed with source and access metadata in:
- `references/PUBLICATION_SOURCES.md`
- `references/publication.bib`

The manuscript does not present those benchmark values as measured project data.

## Code availability
The reproducible local code is contained in:
- `src/mini_feed.py`
- `src/publication_upgrade.py`
- `src/generate_publication_figures.py`
- `src/coolprop_compressor_validation.py`

The project has not yet been authorized for public repository publication.

## Software
Core:
- Python 3.13.x;
- standard library only.

Independent validation:
- CoolProp 8.0.0;
- NumPy 2.5.2.

Pinned optional requirements are in `requirements-publication-validation.txt`.

## Reproducibility evidence
- core validation: 27/27 tests passed;
- clean standard-library venv: 27/27 tests passed;
- independent CoolProp validation: 6/6 tests passed;
- preprint-v2 reconciliation: 29/29 checks passed.

## Artifact integrity
`artifacts/publication_release_manifest.json` records SHA-256 hashes and file sizes for the selected publication-candidate files.

## Public release status
No DOI, repository URL, archival deposit, or public release is currently claimed.
