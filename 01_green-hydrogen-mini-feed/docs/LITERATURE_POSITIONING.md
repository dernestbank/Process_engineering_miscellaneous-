# Literature Positioning and Contribution

## Research / engineering question
For a 3,000 kg/day PEM hydrogen facility, how much confidence can be placed in a preliminary mini-FEED screening package when process balances, hydrogen compression, lifecycle degradation/replacement and techno-economic sensitivity are made reproducible and independently cross-checked?

## What this project is not
This work is **not** a novel PEM electrochemistry model, vendor design, EPC estimate, bankable feasibility study, H2A implementation or code-compliance review. Those areas already have mature literature and/or formal engineering processes.

## Closest prior work

### DOE PEM targets and H2A
DOE provides technology status/targets for PEM stack/system performance, durability and cost, while H2A provides a transparent discounted-cash-flow methodology for hydrogen production studies. The project uses those as benchmark/methodology context rather than presenting a simplified LCOH equation as a replacement for H2A.

### High-pressure electrolysis vs mechanical compression
Hancke et al. (2022) compare ~30 bar PEM plus mechanical compression with higher-pressure electrolysis up to 700 bar and show that compression strategy is a genuine system-level tradeoff. That literature makes it inappropriate to treat the original 31→351 bar compressor screen as a universal design choice.

### Degradation and replacement
Recent degradation-aware TEA studies explicitly connect voltage degradation, yield/efficiency loss, stack lifetime and replacement to hydrogen cost. A 2025 open-access study reports degradation-related LCOH changes and stack-replacement effects; Arnold et al. (2025) show that degradation assumptions can move optimal replacement timing by years.

### Broad TEA literature
A 2025 Applied Energy review finds electricity cost dominates LCOH across electrolyzer technologies and emphasizes regional/site-specific assumptions. Therefore a small electricity/CAPEX grid is useful but insufficient as a publication-level robustness argument.

## Narrow contribution of this work
The defensible contribution is a **reproducible engineering integration and validation package**:
1. process mass/energy and preliminary BOP equipment screening;
2. explicit assumption/source classification;
3. current standards context without false compliance claims;
4. compressor-equation cross-validation against an independent Peng–Robinson DWSIM workflow plus NIST-Shomate screen;
5. a solver-success/physics-failure negative control inherited from the DWSIM validation workflow;
6. discounted lifecycle costing with stack replacement;
7. two degradation boundaries: constant-production/unrestricted-power and fixed-electrolyzer-power;
8. deterministic DOE status/target/ultimate scenarios;
9. a seeded 2,000-point Latin-hypercube exploration of bounded technology/economic scenario space;
10. machine-readable artifacts and tests.

## Novelty boundary
The individual equations and cost concepts are not novel. Potential publication value comes from **transparent integration, cross-project V&V, negative-control evidence and reproducible engineering documentation**. A credible outlet would be an open technical report/preprint, methods note, engineering case study or educational/reproducibility article. A claim of research novelty suitable for a high-impact hydrogen journal would require additional original data, model development or comparative validation.
