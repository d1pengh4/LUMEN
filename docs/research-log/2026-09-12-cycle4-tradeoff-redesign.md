# Cycle-4 targeted redesign — attacking the affinity↔synthesizability trade-off (2026-09-12)

## Why (from the matched-control-validated cycle-3 GPU result)
Within the makeable α-ketoamide family, the only CNNaffinity ≥7.0 hit
(`D90b7bb152662` = 7.10) has a `not_found` route (a specific 3,4-difluoro-PYRIDYL
cap); the route-solved members cap at ~6.79 (D04, chlorofluoro-benzyl) and the
cyano-pyridyl caps (De3 6.73 / D07 6.57) are routable. User DECISION GATE: one
targeted cycle-4 attacking the trade-off, not blind regeneration.

## Critical calibration finding — fast ML cannot rank cap affinity here
For the 9 cycle-3 ketoamides, fast-ML `pred_pchembl` vs actual GNINA CNNaffinity is
uncorrelated / inverted at the top:
- D90b: pred 5.49 (mid-low) → GNINA 7.10 (highest)
- D38 : pred 6.05 (highest) → GNINA 6.39 (lowest)
So `pred_pchembl` MUST NOT be used to pick cap winners. The fast ML is used only for
gross developability/domain gating; GNINA (matched-control-validated at AUC 0.76875)
is the sole affinity arbiter. Consequence: cycle-4 selects for DIVERSITY + ROUTABILITY
locally, and lets GNINA decide affinity.

## What was done (GPU-free)
1. `src/generation/design_ketoamide_cycle4.py`: enumerated 136 ketoamide cap variants
   (4 acyl × 2 ring × 17 (hetero)aryl-methylamine caps). 135/136 pass in-domain +
   developability + model-agreement gate; 12 novel (Tanimoto<0.4). Output in
   `results/design/2026-09-12-cycle4/`. (Ranking by pred_pchembl deliberately ignored.)
2. Built 17 cap-representatives on the D90b context (1Me-cyclopentyl + pipecolate),
   one clean variable = the cap. `retro_queue_cycle4.csv`.
3. `scripts/retro_screen_cycle4.py` (aizynth, reuses frozen cycle-3 config/models):
   **routability result = 17/17 SOLVED, 0 not_found** (3–4 steps each). Routes in
   `results/design/2026-09-12-cycle4/retrosynthesis/`. The high-affinity heteroaryl
   direction (mono-halo / cyano pyridylmethyl) IS makeable — D90b's unmakeable cap was
   the specific difluoropyridyl; its neighbours are routable.

## Result / status
Confirmed a set of routable caps in the high-affinity direction. Synthesizability was
screened BEFORE GPU (the trade-off lever), so cycle-4 will not repeat "best binder is
unmakeable". `gnina_queue_cycle4.csv` = 17 routable cap-reps, ready for the matched-
control GNINA gate. **No affinity claim yet — GNINA pending.** full_project_passes = 0.

## Next
Run the checkpointed control-first GPU validation on the 17 cycle-4 candidates
(smoke + 60 matched controls + 17 candidates), only on user GPU go. Compare against
cycle-3 anchors D04 6.79 / De3 6.73 / D07 6.57 / D90b 7.10. Success = a routable cap
that GNINA scores ≥7.0 (would be the first makeable-AND-potent full candidate).
