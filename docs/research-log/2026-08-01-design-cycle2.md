# Design cycle 2 — rigid + low-logP lead (2026-08-01)

Local CPU (ML). `src/generation/design_nextgen2.py`; `results/phase2b/nextgen2_candidates.csv`.
Built on the GNINA finding that rigidification helps but raises logP: keep the winning rigid
scaffolds (3-aryl direct / 3-aryloxy) and add polar/low-logP sulfonyls to cut logP.

## Result — a candidate that fixes BOTH of R2's weaknesses at once
Best (call it R2-v2): `COc1ccc(S(=O)(=O)N2CCC[C@@H](c3ccc(F)c(F)c3)C2)cc1`
= 4-methoxyphenylsulfonyl-3-(3,4-difluorophenyl)piperidine.
| | R2 | aryl_CC | **R2-v2** |
|---|---|---|---|
| ML pred_pchembl | 6.38 | 6.43 | **6.50** |
| logP | 4.64 | 4.84 | **3.54** |
| rotatable bonds | 5 | 3 | **4** |
| QED | 0.69 | 0.73 | **0.83** |
| novelty (Tanimoto) | 0.33 | 0.34 | 0.35 |
| binder_prob | 0.41 | 0.39 | 0.41 |

R2-v2 combines the rigid 3-aryl scaffold (fewer rotatable bonds → better predicted pose
retention) with a polar 4-methoxy sulfonyl (logP 3.54, ~1 unit below R2) while keeping/
raising predicted potency and QED, staying novel and model-agreed. 3 more candidates also
hit rigid(rotB≤4) + logP≤4 + pred≥6.2 (3-Cl, 4-F, Ph sulfonyl on the 3-aryloxy scaffold).

## Honest scope
ML predicts potency, not the GNINA affinity or MD pose. R2-v2 must be GNINA-validated (does
the 4-OMe sulfonyl keep affinity, given the 4-OMe *ether* variant earlier dropped to 6.32?)
and MD-tested (does the rigid 3-aryl scaffold hold the pose?). Queued for GPU. But on the
combined ML/developability axes, R2-v2 is the best-designed lead so far — a real cycle-2
improvement addressing both of R2's weaknesses.
