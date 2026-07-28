# Retrosynthesis-in-the-loop GA — breaking the affinity<->synthesizability trade-off (2026-07-28)

Roadmap: G4 breakthrough attempt. Local CPU. `lumen` GA + persistent `aizynth` worker.
Scripts: `src/generation/ga_optimize_retro.py`, `src/scoring/aizynth_worker.py`.

## Why
The G4 retrosynthesis log's own conclusion was that SA score is a weak proxy for
routability (9/10 SA-easy GA winners still had no catalog route) and that "retrosynthesis
(not SA) must be the in-loop filter to actually break" the affinity<->synthesizability
trade-off. This is the first attempt to put a REAL AiZynthFinder catalog-route check
inside the optimization loop, via a persistent worker so the ZINC stock loads once.

## Architecture
GA (BRICS recombination, `lumen` env) hill-climbs pred_pchembl under developability +
applicability-domain + model-agreement (binder_prob) gates; each surviving candidate must
also pass a HARD AiZynthFinder solvability gate answered by `aizynth_worker.py` (aizynth
env) over a stdin/stdout line protocol. Fragment pool seeded with 8 known catalog-routable
molecules. Fast in-loop config: return_first, 60 s / 120-iter cap (solvable ~1 s,
unsolvable ~60 s). Cross-env handshake verified (aspirin solved 1.9 s; L1 core unsolved 61 s).

## v1 result (strict gates, potency-ordered retro) — 0 routable; INCONCLUSIVE
6 generations, 38 AiZynth calls, **0 catalog-routable molecules** survived the combined
gate. But this run had a **sampling bias that makes the 0 inconclusive**: retro was
checked in *descending pred_pchembl* order and only the top ~15/gen, so the expensive
budget was spent on the highest-potency (= novel-core = unroutable) candidates and never
reached the lower-potency region where routable molecules live. The 8 routable seeds also
failed the cheap gate (small acids, MW<250 / low QED) so provided fragments only.
Log archived: `results/phase2b/ga_retro_run_v1.log`.

## v2 fix (running)
Spend the AiZynth budget on the **lowest-SA (most-likely-routable) candidates first**
(SA-ascending, SA<=4.0 eligibility), over a wide 150-candidate potency pool; relaxed
gates (binder_prob>=0.35, QED>=0.50). Selection among routable survivors still maximises
pred_pchembl -> finds the *most potent routable* molecule instead of asking *is the most
potent one routable*. Side benefit: prioritising likely-routable means more fast (solved)
checks, fewer 60 s timeouts -> cheaper run. Result pending.
