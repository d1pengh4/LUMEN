# Non-immunosuppression-by-design structural scorecard (2026-07-28)

Roadmap: G7 extension (safety differentiator). Local CPU, `lumen` env.
Script: `src/scoring/immunosuppression_geometry.py`.
Output: `results/selectivity/immunosuppression_geometry.csv`.

## Why
The entire LUMEN thesis is "activate the BMP axis like FK506 but WITHOUT
immunosuppression." Until now that rested on one *asserted* design rule (avoid the
calcineurin-recruiting 40s loop, residues 32-45). It had never been **quantified** for
the actual leads. The 1TCO ternary complex (calcineurin A+B / FKBP12 / FK506) plus two
crystal ligands give a built-in benchmark: **FK506 (1FKF) recruits calcineurin
(immunosuppressive)** vs **GPI-1046 (1F40) does not (non-immunosuppressive)**.

## Method (identical treatment for every ligand -> fair)
Reference frame = 1TCO; calcineurin body = chains A+B, FKBP12 = chain C. Each source
structure's FKBP12 CA atoms superposed onto 1TCO chain C (align RMS 0.54-0.57 A over
107 CA), transform applied to the ligand, then measure the ligand's reach into the
calcineurin-recruiting zone. Leads = docked poses (`results/selectivity/dock/`), same
FKBP12 receptor; benchmarks = crystal ligand coordinates. Geometry only, no learned
score (consistent with the project's no-unvalidated-selectivity-score rule).

## Result
| ligand | min dist -> calcineurin (A) | atoms <6A | **frac atoms engaging** | n_heavy | min dist -> 40s loop (A) |
|--------|-----|-----|-----|-----|-----|
| **FK506** (immunosuppressant) | **1.00** | **39** | **0.68** | 57 | 3.15 |
| GPI-1046 (non-immuno benchmark) | 1.79 | 13 | 0.50 | 26 | 4.03 |
| L1 | 2.90 | 16 | 0.50 | 32 | 3.70 |
| L2 | 1.92 | 12 | **0.43** | 28 | 3.46 |
| L3 | 3.36 | 15 | 0.47 | 32 | 3.78 |

- FK506 is the clear outlier on **both** axes: it comes closest to calcineurin (1.0 A)
  and projects the largest fraction of its atoms (0.68) into the recruiting zone.
- **All three leads cluster with the non-immunosuppressive benchmark GPI-1046** (frac
  0.43-0.50 vs FK506's 0.68); the discrimination survives normalization for FK506's
  larger size, so it is not a size artifact.
- **L2 is the "safest-looking"** (frac 0.43, fewest engaging atoms) -- and L2 is also
  the lead that contacts both FKBP12-vs-FKBP12.6 handles (Trp59+Ile90) and is the most
  drug-like (QED 0.72, smallest MW 392). Converging evidence that L2 is the best
  all-round lead.

## Honest scope / caveats
- n=2 crystallographic anchors (one positive, one negative); the lead poses are
  **docked**, not crystal; the analysis is static geometry, not recruitment energetics.
  So this is a **structural plausibility argument** (does a lead pattern like the safe
  ligand or the immunosuppressant?), NOT a validated predictor.
- The decisive test remains experimental: the calcineurin phosphatase / NFAT-luciferase
  counter-screen (PATH_TO_VALIDATION Tier 2). This scorecard *strengthens the prior*
  for that assay and gives the design a quantified safety narrative for the IP/startup case.
