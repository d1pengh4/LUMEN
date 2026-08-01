# Lead optimization — rigidified R2 analogs to fix marginal pose stability (2026-08-01)

Roadmap: lead optimization for the startup asset. Local CPU (ML only — light).
Script: `src/generation/design_rigidified.py`; data: `results/phase2b/rigidified_analogs.csv`.

## Why
R2 is GNINA-validated (6.70) but MD-marginal (RMSD mean 2.90 / max 4.30) — it stays in the
pocket but does not hold the docked pose like L1-L3. Likely cause: the flexible -O-CH2-Ar
ether linker (R2 has 5 rotatable bonds) lets the difluoroaryl swing. Rigidifying (pre-
organizing) the linker is a standard med-chem fix that can improve pose retention and
residence time — provided it keeps potency, novelty, and synthesizability.

## Result — two strong pre-organized candidates (keep potency, fewer rotatable bonds)
| candidate | change | rot bonds | pred_pchembl | binder_prob | novelty | makeable route |
|---|---|---|---|---|---|---|
| R2 (reference) | -O-CH2-Ar | 5 | 6.38 | 0.41 | 0.33 | 2-step (baseline) |
| **aryl_CC** | 3-aryl direct (no O) | **3** | **6.43** | 0.39 | 0.34 | 3-arylpiperidine via cross-coupling |
| **aryloxy_O** | 3-aryloxy (no benzylic CH2) | 4 | 6.42 | **0.43** | 0.32 | aryl ether (SNAr / Chan-Lam) |

`O=S(=O)(c1cc(Cl)cc(Cl)c1)N1CCC[C@@H](c2ccc(F)c(F)c2)C1`  (aryl_CC, 3,5-diCl)
`O=S(=O)(c1cc(Cl)cc(Cl)c1)N1CCC[C@@H](Oc2ccc(F)c(F)c2)C1`  (aryloxy_O, 3,5-diCl)

Both cut R2's rotatable bonds (5 -> 3/4) while holding predicted potency (>= 6.38),
model agreement, novelty (<0.4), and developability, and stay in a catalog-makeable class.

## Honest scope
ML predicts potency, not pose stability — these are *hypotheses* that pre-organization will
improve MD retention. The design logic (fewer rotatable bonds -> less pose entropy -> tighter
retention) is sound med-chem but must be confirmed by GNINA + MD (GPU; currently Colab
rate-limited -> queued). This is incremental lead-opt within the shallow-pocket potency
ceiling (won't exceed ~pred 6.5); its value is a *more stable, still-makeable* lead, which
is exactly what justifies spending synthesis money. The step-change remains wet-lab.

## Next
When GPU frees: GNINA + 1 ns MD on aryl_CC and aryloxy_O (3,5-diCl and Ph variants) vs R2 as
the control — does reducing rotatable bonds lower the ligand RMSD? If yes, a rigidified
analog becomes the new lead (validated affinity + stable pose + makeable).
